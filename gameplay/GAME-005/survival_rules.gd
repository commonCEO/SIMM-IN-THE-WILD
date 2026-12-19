## GAME-005: browser 0.6 survival and recovery as portable Godot 4 GDScript.
##
## Hunger and starving, desert heat and thirst, lava outdoors and in the volcano
## cave, the eruption, eating and drinking, the clock (day, night, dawn), resting
## at camp or in bed until morning, the house order that finishes on a new day,
## the defeat and what it keeps, and what a save and load keeps. It starts from
## the GAME-004D combat module (the same frame update, damage, protection,
## defeat, bats, arrows and Nups following) so a defeat from any cause runs the
## same code as in 0.6.
##
## Static functions over one in-memory world Dictionary `w` that holds what the
## browser keeps in module scope (src/game.js:26-52): the saved `state`, the
## animals, zombies, bats and arrows, the aim, the bow charge, the protection
## timer, the defeat overlay, the action cooldown, the tool in hand, the held
## keys, the pad's previous buttons, the pause flag and the RNG seed.
##
## Each function copies one browser function; the line it copies is named above
## it. Numbers, order of checks and frame order follow 0.6 exactly, including
## behaviour the README lists as possible problems. Nothing here reads files,
## the scene tree or the clock: the caller passes dt, the pad state and the
## time in milliseconds.
##
## Injected by the caller:
##   w.terrain  an Object with blocked(w, x, y, enemy, in_cave) -> bool,
##              water(x, y) -> bool and is_sheltered(w) -> bool.
##              fixtures/arena.gd is the test terrain. Biomes, lava and the
##              eruption are the real 0.6 functions (biome_at, lava_at).
##   w.names    item id -> display name, for the full-bag toast.
##   w.item_ids every inventory id, so a fresh state has the same bag keys.
## Events go to w.log as strings: "sound:<id>", "notify:<text>", "save",
## "menu:<kind>", "interact", "alien", "jump", "fishing".
extends RefCounted

const TILE := 32
const WORLD_W := 192          # src/model.js:1 WORLD.width
const WORLD_H := 144          # src/model.js:1 WORLD.height
const BASE := Vector2i(31 * 32, 29 * 32)      # game.js:27
const CAVE := Vector2i(65 * 32, 29 * 32)      # model.js:1 WORLD.cave
const VOLCANO := Vector2i(132 * 32, 112 * 32) # model.js:1 WORLD.volcano
const DUNGEON_SPAWN := Vector2i(32 * 32, 29 * 32)  # model.js:245
const STACK_SIZE := 20        # model.js:3
const DROP_LIFETIME := 600    # model.js:4
const TOOLS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]  # model.js:7
const HOSTILE_TYPES := ["wolf", "bear", "skeleton", "polarBear", "troll", "jaguar"]  # model.js:2
const CREATURE_HEALTH := {"rabbit": 1, "snowHare": 1, "deer": 3, "ibex": 3, "fox": 2, "arcticFox": 2, "wolf": 4,
	"bear": 7, "polarBear": 8, "skeleton": 4, "troll": 4, "jaguar": 5}  # model.js:240
const CREATURE_LOOT := {"zombie": {"cloth": 2, "bone": 1}, "skeleton": {"bone": 2, "ironOre": 1}, "bat": {"cloth": 1},
	"wolf": {"fang": 1, "fur": 1, "meat": 1}, "bear": {"fur": 3, "meat": 2}, "polarBear": {"fur": 3, "frostShard": 1},
	"troll": {"trollMoss": 2, "stone": 2}, "jaguar": {"fang": 2, "fur": 1}, "fox": {"fur": 1}, "arcticFox": {"fur": 1},
	"snowHare": {"meat": 1}, "ibex": {"fur": 1, "meat": 2}}  # model.js:222
const LOADABLE_WILDLIFE := ["rabbit", "deer", "fox", "snowHare", "arcticFox", "ibex"]  # game.js:103, plus HOSTILE_TYPES
const VOLCANO_POOLS := [[11, 25], [13, 44], [41, 42], [51, 9]]  # game.js:505
const NEAR_BATS := 3          # game.js:106
const DEEP_BATS := [[14, 29], [19, 46], [46, 46], [58, 28], [54, 12], [62, 12]]  # game.js:108
const PAD_DEADZONE := 0.18    # game.js:574
const MSG_LOOT := "Saak j\u00e4i maha \u2014 korja A / E-ga \u00fcles."        # game.js:414
const MSG_BAG_FULL := "%s j\u00e4i maha \u2014 seljakott on t\u00e4is."           # game.js:345
const MSG_MORNING := "Uus hommik. K\u00f5ik asjad on alles."                     # game.js:472
const MSG_NIGHT := "\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind."  # game.js:508
const MSG_DAWN := "Algab uus p\u00e4ev! Elasid \u00f6\u00f6 \u00fcle."           # game.js:508
const MSG_CAVE := "Uuri koopasaale. V\u00e4ljap\u00e4\u00e4s on valguskaare juures."  # game.js:389
const MSG_HOUSE := "Sinu kodu. Puhka voodis v\u00f5i sisusta tuba."             # game.js:72
const MSG_NO_TOOL := "Meisterda k\u00f5igepealt see t\u00f6\u00f6riist."           # game.js:341
const MSG_WELCOME_BACK := "Tere tagasi, Simm!"                                   # game.js:125
const MSG_FIRST_START := "Karjon teab, kus koobas peitub. A / E suhtleb v\u00f5i h\u00fcppab. View / I avab men\u00fc\u00fc."
const MSG_STARVE := "K\u00f5ht on t\u00fchi! S\u00f6\u00f6 marju."               # game.js:510
const MSG_METEOR := "T\u00e4helangus ida pool! Sealt saabub v\u00e4ike k\u00fclaline."  # game.js:509
const MSG_NEST := "Nups t\u00f5i baasi marju!"                                 # game.js:476
const MSG_WALL := "Sein l\u00f5hutud. Pool puidust j\u00e4i maha."               # game.js:406
const MSG_HOME := "Oma kodu! Sinu esimene turvaline tuba on valmis."             # game.js:516
const MSG_CAVE_FOUND := "Leidsid peidetud koopa!"                                # game.js:506
const MSG_HEAT := "PALAV! JOO VETT V\u00d5I LEIA OAAS."                          # game.js:507
const MSG_LAVA := "Laava p\u00f5letab! Astu tumedale kivile ja hoia kraatrist eemale."  # game.js:505
const MSG_NO_FOOD := "Korja marju v\u00f5i valmista l\u00f5kkel s\u00fc\u00fca."    # game.js:420
const MSG_ATE := "%s \u00b7 +%d k\u00f5htu"                                      # game.js:420
const MSG_GOOD_MORNING := "HEA HOMMIK!"                                           # game.js:808
const MSG_HOUSE_READY := "Sinu maja on valmis! Uks ootab laagrist edelas."        # game.js:808, :811
const BAG_DRANK := "J\u00f5id vett. Janu"                                         # game.js:63
const BAG_HEAT := "Kuumus"                                                         # game.js:63
const BAG_USED := "Kasutasid"                                                      # game.js:63
const BAG_NOT_NEEDED := "Praegu pole vaja \u2014 ese j\u00e4i alles."            # game.js:63
## game.js:420: eat() takes the first of these the bag holds.
const EAT_ORDER := ["stew", "cookedFish", "roast", "bakedPotato", "carrot", "banana", "berries"]
## model.js:264 foodValues (eat at game.js:420 uses the same numbers): [hunger, hearts].
const FOOD_VALUES := {"banana": [22, 1], "stew": [65, 3], "roast": [40, 2], "cookedFish": [45, 2], "berries": [25, 1],
	"carrot": [30, 1], "bakedPotato": [35, 1]}
const SEA_X := 164            # model.js:1 WORLD.seaX
const LAKE := Vector2i(110 * 32, 65 * 32)  # model.js:104 and game.js:640, the desert oasis
## model.js:252-256 housePlans: days from the order to the finished house.
const HOUSE_DAYS := {1: 3, 2: 3, 3: 3}
## game.js:373: the camp rest spot (base + (-55, 6)), reach 35 px.
const CAMP_REST := Vector2(31 * 32 - 55, 29 * 32 + 6)
const CAMP_REST_REACH := 35.0


# ---------- world ----------

## A fresh browser state (model.js:9) with the given inventory ids.
static func fresh_state(item_ids: Array) -> Dictionary:
	var inv := {}
	for id in item_ids:
		inv[id] = 0
	return {"inventory": inv, "bagSlots": 20, "gathered": {"wood": 0, "stone": 0, "berries": 0}, "tools": ["hand", "axe"],
		"buildings": [], "skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0}, "level": 1, "xp": 0, "points": 0,
		"health": 5, "hunger": 100, "day": 1, "time": 0, "worldAge": 0, "drops": [], "crystalFound": false,
		"alienFriend": false, "alienFollowing": true, "alien": null, "shelterFound": false, "nightsSurvived": 0,
		"beaconBuilt": false, "meteorArrived": false, "inCave": false, "stumpsRemoved": [], "regrowth": {},
		"wildlifeReturns": [], "effects": {}, "thirst": 100, "heat": 0, "camera": 0, "jump": 0, "interior": null,
		"roomItems": [], "npcQuests": {}, "harvested": 0, "whalesReleased": 0, "boatId": null, "worldVersion": 6,
		"home": {"level": 0, "x": 24, "y": 33, "order": null}, "caveKind": null, "caveDiscovered": false,
		"rainbow": null, "rainbowCheckedDay": 0,
		"player": {"x": BASE.x, "y": BASE.y + 64, "face": 1, "walk": 0}}


## The module-scope variables of game.js:26-52 around a state.
static func new_world(state: Dictionary, terrain: Object, names: Dictionary, item_ids: Array) -> Dictionary:
	return {"state": state, "terrain": terrain, "names": names, "item_ids": item_ids,
		"animals": [], "zombies": [], "bats": [], "arrows": [], "pickups": [], "log": [],
		"seed": 1742, "save_found": false, "assets_ready": true, "started": false, "paused": false,
		"elapsed": 0.0, "keys": {}, "tool": 0, "build_type": null, "action_cooldown": 0.0, "autosave": 0.0,
		"pad_previous": {}, "menu_kind": null, "input_mode": "mouse", "aim": {"x": 1.0, "y": 0.0}, "charge": null,
		"invulnerable": 0.0, "damage_flash": 0.0, "death": null, "fishing": null, "meteor_fall": null,
		"world_tick": 0.0, "whale_held": false, "pointer": null, "pad_read_at": 0.0, "cliff_hint_until": 0.0,
		"stored": null, "bag_feedback": ""}


# ---------- small browser helpers ----------

## V8's Math.hypot for two numbers (Kahan sum over the scaled squares), so
## distances match the browser to the last bit.
static func hypot(a: float, b: float) -> float:
	var x := absf(a)
	var y := absf(b)
	var m := maxf(x, y)
	if m == 0.0:
		return 0.0
	var total := 0.0
	var comp := 0.0
	for v in [x, y]:
		var n: float = v / m
		var summand := n * n - comp
		var prelim := total + summand
		comp = (prelim - total) - summand
		total = prelim
	return sqrt(total) * m


## game.js:29, the LCG behind rand().
static func rand(w: Dictionary) -> float:
	w.seed = (int(w.seed) * 1664525 + 1013904223) & 0xFFFFFFFF
	return float(w.seed) / 4294967296.0


static func _log(w: Dictionary, line: String) -> void:
	w.log.append(line)


static func _sound(w: Dictionary, id: String) -> void:
	_log(w, "sound:" + id)


static func _notify(w: Dictionary, text: String) -> void:
	_log(w, "notify:" + text)


static func _index_of(list: Array, e) -> int:
	for i in list.size():
		if is_same(list[i], e):
			return i
	return -1


static func _skill(st: Dictionary, id: String) -> float:
	var v = st.skills.get(id, 0)
	return 0.0 if v == null else float(v)


static func _gear(st: Dictionary, id: String) -> bool:
	var g = st.get("gear", null)
	return g is Dictionary and bool(g.get(id, false))


static func _cave_kind(st: Dictionary) -> String:
	var k = st.get("caveKind", null)
	return "forest" if k == null or k == "" else str(k)


static func _entity_cave_kind(e: Dictionary) -> String:
	var k = e.get("caveKind", null)
	return "forest" if k == null or k == "" else str(k)


static func _in_cave(st: Dictionary) -> bool:
	return bool(st.get("inCave", false))


## game.js:56
static func is_outside(w: Dictionary) -> bool:
	return not _in_cave(w.state) and w.state.get("interior", null) == null


static func blocked(w: Dictionary, x: float, y: float, enemy := false, in_cave = null) -> bool:
	var c: bool = _in_cave(w.state) if in_cave == null else bool(in_cave)
	return w.terrain.blocked(w, x, y, enemy, c)


static func tool_id(w: Dictionary) -> String:
	return TOOLS[int(w.tool)]


## model.js:125
static func rotate_vector(x: float, y: float, quarter: int) -> Dictionary:
	var q := ((quarter % 4) + 4) % 4
	if q == 0:
		return {"x": x, "y": y}
	if q == 1:
		return {"x": -y, "y": x}
	if q == 2:
		return {"x": -x, "y": -y}
	return {"x": y, "y": -x}


# ---------- rules copied from src/model.js ----------

## model.js:78
static func gain_xp(st: Dictionary, n: float) -> void:
	st.xp = st.xp + n
	while st.xp >= st.level * 35:
		st.xp = st.xp - st.level * 35
		st.level = st.level + 1
		st.points = st.points + 1


## model.js:79
static func max_health(st: Dictionary) -> int:
	return 5 + int(_skill(st, "combat")) + (1 if _gear(st, "charm") else 0) + (3 if _skill(st, "guardian") else 0)


static func used_slots(st: Dictionary) -> int:
	var n := 0
	for k in st.inventory:
		n += ceili(float(st.inventory[k]) / STACK_SIZE)
	return n


## model.js:84
static func add_item(st: Dictionary, id: String, amount) -> bool:
	if not st.inventory.has(id) or not (amount is int or (amount is float and amount == floor(amount))) or amount < 0:
		return false
	var old = st.inventory[id]
	st.inventory[id] = old + amount
	if used_slots(st) > int(st.get("bagSlots", 20) if st.get("bagSlots", 20) else 20):
		st.inventory[id] = old
		return false
	return true


## model.js:87, with charge in seconds.
static func bow_stats(st: Dictionary, charge: float) -> Dictionary:
	var quick := _skill(st, "quickdraw") != 0.0
	var power := minf(1.0, maxf(0.0, charge) / (0.78 if quick else 1.2))
	return {"power": power, "range": 120.0 + power * 300.0, "speed": 220.0 + power * 220.0,
		"damage": 1.0 + power * 3.0 + (2.0 if _gear(st, "bow") else 0.0) + _skill(st, "combat") + (1.0 if quick else 0.0)}


## model.js:82
static func advance_time(st: Dictionary, dt: float) -> void:
	st.worldAge = st.get("worldAge", 0) + dt
	st.time = st.time + dt
	while st.time >= 360:
		st.time = st.time - 360
		st.day = st.day + 1
	st.hunger = maxf(0.0, st.hunger - dt * 0.045)
	var kept := []
	for d in st.get("drops", []):
		if d.expires > st.worldAge:
			kept.append(d)
	st.drops = kept


## model.js:103
static func coast_at(y: float) -> float:
	return SEA_X + sin(y / 32 * 0.07) * 4 + sin(y / 32 * 0.17) * 2


## model.js:105-112, the real biome map.
static func biome_at(x: float, y: float) -> String:
	var tx := x / 32
	var ty := y / 32
	var wave := sin(tx * 0.13) * 0.08 + cos(ty * 0.19) * 0.06
	if tx >= coast_at(y):
		return "sea"
	if hypot((tx - 132) / 18, (ty - 112) / 20) < 1 + wave:
		return "volcano"
	if hypot((tx - 94) / 49, (ty - 14) / 29) < 1 + wave:
		return "snow"
	if hypot((tx - 54) / 49, (ty - 105) / 36) < 1 + wave:
		return "jungle"
	if hypot((tx - 110) / 29, (ty - 64) / 29) < 1 + wave:
		return "desert"
	return "forest"


## model.js:249: thin lava lines across the volcano biome, none within 3 tiles
## of the crater centre.
static func lava_at(x: float, y: float) -> bool:
	var tx := x / 32
	var ty := y / 32
	return biome_at(x, y) == "volcano" and absf(sin(tx * 0.41) + cos(ty * 0.39)) < 0.10 and hypot(tx - 132, ty - 112) > 3


## model.js:250: a 240 s cycle of world age; 215 to 225 s warning, 225 to 240 s erupting.
static func eruption_phase(age: float) -> String:
	var t := fmod(age, 240.0)
	return "erupting" if t >= 225 else ("warning" if t >= 215 else "quiet")


## game.js:640
static func lake_water_near(st: Dictionary) -> bool:
	return hypot(st.player.x - LAKE.x, st.player.y - LAKE.y) < 70


## model.js:257
static func home_state(st: Dictionary) -> Dictionary:
	if st.get("home", null) == null:
		st.home = {"level": 0, "x": 24, "y": 33, "order": null}
	return st.home


## model.js:261
static func complete_house(st: Dictionary) -> bool:
	var h := home_state(st)
	if h.get("order", null) == null or st.day < h.order.readyDay:
		return false
	h.level = h.order.level
	h.order = null
	return true


## model.js:265-270 useInventoryItem, food and water only (potions are not part
## of this package). Returns {ok, reason} or {ok, thirst}.
static func use_inventory_item(st: Dictionary, id: String) -> Dictionary:
	if not st.inventory.get(id, 0):
		return {"ok": false, "reason": "empty"}
	if id == "water":
		if st.thirst >= 100 and st.heat <= 0:
			return {"ok": false, "reason": "full"}
		var before: float = st.thirst
		st.thirst = minf(100.0, st.thirst + 60)
		st.heat = maxf(0.0, st.heat - 35)
		st.inventory.water = st.inventory.water - 1
		return {"ok": true, "thirst": st.thirst - before}
	if FOOD_VALUES.has(id):
		if st.hunger >= 100 and st.health >= max_health(st):
			return {"ok": false, "reason": "full"}
		var v: Array = FOOD_VALUES[id]
		st.inventory[id] = st.inventory[id] - 1
		st.hunger = minf(100.0, st.hunger + v[0])
		st.health = minf(max_health(st), st.health + v[1])
		return {"ok": true}
	return {"ok": false, "reason": "full"}


## model.js:151
static func tick_effects(st: Dictionary, dt: float) -> void:
	for k in st.effects.keys():
		st.effects[k] = maxf(0.0, st.effects[k] - dt)
	st.jump = maxf(0.0, st.get("jump", 0) - dt)


## model.js:157-159. Changes a.chasing as the browser does.
static func predator_intent(a: Dictionary, p: Dictionary, peace := false) -> String:
	var d := hypot(a.x - p.x, a.y - p.y)
	var home := hypot(p.x - a.homeX, p.y - a.homeY)
	if peace:
		a.chasing = false
		return "home"
	if a.type == "bear" or a.type == "polarBear":
		a.chasing = home < 125
		return "chase" if a.chasing else "home"
	if d < 150:
		a.chasing = true
	if d > 350:
		a.chasing = false
	return "chase" if a.get("chasing", false) else "home"


## model.js:222
static func creature_loot(type: String) -> Dictionary:
	if CREATURE_LOOT.has(type):
		return CREATURE_LOOT[type]
	return {"meat": 3 if type == "deer" else 1}


## model.js:240
static func creature_health(type: String) -> int:
	return CREATURE_HEALTH.get(type, 1)


## model.js:213
static func reset_hostiles_after_defeat(st: Dictionary, animals: Array) -> void:
	for a in animals:
		if not HOSTILE_TYPES.has(a.type):
			continue
		if a.get("homeX", null) is float or a.get("homeX", null) is int:
			if a.get("homeY", null) is float or a.get("homeY", null) is int:
				a.x = a.homeX
				a.y = a.homeY
		a.chasing = false
		a.calmUntil = st.worldAge + 12


# ---------- game.js: saving, tools, menus, scenes ----------

## game.js:124. The save is a JSON string kept in w.stored.
static func save(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var copies := []
	for a in w.animals:
		copies.append(a.duplicate(true))
	st.wildlife = copies
	st.depleted = []
	st.stumpsRemoved = []
	w.stored = JSON.stringify({"version": 6, "state": st}, "", false, true)
	_log(w, "save")


## game.js:341
static func select_tool(w: Dictionary, i: int) -> void:
	if i >= 0 and i < TOOLS.size() and w.state.tools.has(TOOLS[i]):
		w.charge = null
		w.fishing = null
		w.tool = i
	else:
		_notify(w, MSG_NO_TOOL)


## game.js:342
static func cycle_tool(w: Dictionary, d: int) -> void:
	for i in TOOLS.size():
		var next := (int(w.tool) + d + TOOLS.size()) % TOOLS.size()
		w.tool = next
		if w.state.tools.has(TOOLS[w.tool]):
			break
	w.charge = null


## The first statements of game.js:283-284 openModal: what any menu does to play.
static func open_modal(w: Dictionary, kind: String) -> void:
	if w.death != null:
		return
	w.charge = null
	w.fishing = null
	w.paused = true
	w.keys = {}
	w.menu_kind = kind
	_log(w, "menu:" + kind)


## game.js:132
static func close_modal(w: Dictionary) -> void:
	w.paused = false
	w.menu_kind = null


## game.js:389 (cave entry after the pickaxe and torch check)
static func enter_cave(w: Dictionary, volcano := false) -> void:
	var st: Dictionary = w.state
	st.caveDiscovered = true
	st.inCave = true
	st.caveKind = "volcano" if volcano else "forest"
	st.player.x = DUNGEON_SPAWN.x
	st.player.y = DUNGEON_SPAWN.y - 48
	w.charge = null
	w.arrows.clear()
	move_alien_scene(w)
	_notify(w, MSG_CAVE)
	save(w)


## game.js:390
static func exit_cave(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.inCave = false
	var exit := VOLCANO if st.get("caveKind", null) == "volcano" else CAVE
	st.caveKind = null
	st.player.x = exit.x
	st.player.y = exit.y + 48
	w.charge = null
	w.arrows.clear()
	move_alien_scene(w)
	save(w)


## game.js:72 enterHouse, for a house whose exit point is `outside`.
static func enter_house(w: Dictionary, id: String, outside: Dictionary) -> void:
	var st: Dictionary = w.state
	st.interior = {"id": id, "level": 0, "outside": outside}
	st.player.x = 6 * 32
	st.player.y = 7.5 * 32
	st.boatId = null
	w.charge = null
	w.arrows.clear()
	w.pointer = null
	st.shelterFound = true
	_notify(w, MSG_HOUSE)
	finish_house_order(w)
	save(w)


## game.js:73
static func leave_house(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var out: Dictionary = st.interior.outside
	st.interior = null
	st.player.x = out.x
	st.player.y = out.y
	w.pointer = null
	save(w)


## game.js:535: the window loses focus.
static func blur(w: Dictionary) -> void:
	w.keys = {}
	w.charge = null
	save(w)


## game.js:106-110: the forest and volcano cave bats, as built on every load.
static func build_bats(w: Dictionary) -> void:
	w.bats.clear()
	for i in NEAR_BATS:
		w.bats.append({"x": float((29 + i * 2) * TILE), "y": float((21 + i % 3) * TILE), "hp": 1, "phase": rand(w) * 6.28, "hit": 0})
	for t in DEEP_BATS:
		w.bats.append({"x": float(t[0] * 32), "y": float(t[1] * 32), "hp": 2, "phase": rand(w) * 6.28, "hit": 0})
	for b in w.bats.duplicate():
		var c: Dictionary = b.duplicate()
		c.caveKind = "volcano"
		w.bats.append(c)


## game.js:125
static func start(w: Dictionary) -> void:
	if not w.assets_ready:
		return
	w.started = true
	if w.state.time >= 300:
		spawn_zombies(w)
	_notify(w, MSG_WELCOME_BACK if w.save_found else MSG_FIRST_START)


## A page load from w.stored: the load steps of game.js:31-43, :103, :106-110
## and start() at :125. Module variables return to their first values.
static func reload_page(w: Dictionary) -> void:
	var saved = JSON.parse_string(w.stored)
	var st: Dictionary = w.state
	var fresh := fresh_state(w.item_ids)
	st.clear()
	st.merge(fresh, true)
	st.player = {"x": BASE.x, "y": BASE.y + 64, "face": 1, "walk": 0}
	var s: Dictionary = saved.state
	for k in s:
		st[k] = s[k]
	var inv: Dictionary = fresh_state(w.item_ids).inventory
	for k in s.inventory:
		inv[k] = s.inventory[k]
	st.inventory = inv
	var skills := {"combat": 0, "craft": 0, "gather": 0, "star": 0}
	for k in s.skills:
		skills[k] = s.skills[k]
	st.skills = skills
	if st.get("drops", null) == null:
		st.drops = []
	if st.get("stumpsRemoved", null) == null:
		st.stumpsRemoved = []
	if st.get("alienFollowing", null) == null:
		st.alienFollowing = true
	st.camera = ((int(st.get("camera", 0)) % 4) + 4) % 4
	st.jump = 0
	w.save_found = true
	w.started = false
	w.paused = false
	w.elapsed = 0.0
	w.keys = {}
	w.tool = 0
	w.build_type = null
	w.action_cooldown = 0.0
	w.autosave = 0.0
	w.pad_previous = {}
	w.menu_kind = null
	w.aim = {"x": 1.0, "y": 0.0}
	w.charge = null
	w.invulnerable = 0.0
	w.damage_flash = 0.0
	w.death = null
	w.fishing = null
	w.pointer = null
	w.world_tick = 0.0
	w.zombies.clear()
	w.arrows.clear()
	w.pickups.clear()
	if st.get("wildlife", null) is Array:
		w.animals.clear()
		for a in st.wildlife:
			var ok_type: bool = LOADABLE_WILDLIFE.has(a.type) or HOSTILE_TYPES.has(a.type)
			if (a.x is float or a.x is int) and (a.y is float or a.y is int) and ok_type and not w.terrain.water(a.x, a.y):
				w.animals.append(a.duplicate(true))
	w.seed = 1742
	build_bats(w)
	start(w)


# ---------- game.js: loot, hits, damage, defeat ----------

## game.js:344-345
static func add_or_drop(w: Dictionary, id: String, n: int, x = null, y = null) -> bool:
	var st: Dictionary = w.state
	var px: float = st.player.x if x == null else x
	var py: float = st.player.y if y == null else y
	var added := add_item(st, id, n)
	if added:
		w.pickups.append({"id": id, "n": n, "x": px, "y": py, "life": 1.5})
	else:
		var room = st.interior.id if st.get("interior", null) != null else null
		var level = st.interior.get("level", 0) if st.get("interior", null) != null else 0
		st.drops.append({"id": id, "amount": n, "x": px, "y": py, "inCave": st.get("inCave", false),
			"caveKind": _cave_kind(st), "room": room, "level": level, "expires": st.worldAge + 600})
		_notify(w, MSG_BAG_FULL % str(w.names.get(id, id)))
	return added


## game.js:414
static func drop_loot(w: Dictionary, e: Dictionary, type: String) -> void:
	var st: Dictionary = w.state
	var loot := creature_loot(type)
	var offset := 0.0
	for id in loot:
		var room = st.interior.id if st.get("interior", null) != null else null
		var level = st.interior.get("level", 0) if st.get("interior", null) != null else 0
		st.drops.append({"id": id, "amount": loot[id], "x": e.x + offset, "y": e.y, "inCave": st.get("inCave", false),
			"caveKind": _cave_kind(st), "room": room, "level": level, "expires": st.worldAge + 600})
		offset += 9
	_notify(w, MSG_LOOT)
	save(w)


## game.js:415-417
static func hit_entity(w: Dictionary, e: Dictionary, damage: float) -> void:
	var st: Dictionary = w.state
	e.hp = e.hp - damage
	if e.hp <= 0:
		var ai := _index_of(w.animals, e)
		if ai >= 0:
			st.wildlifeReturns.append({"at": st.worldAge + 720, "animal": e.duplicate(true)})
			w.animals.remove_at(ai)
			if HOSTILE_TYPES.has(e.type):
				drop_loot(w, e, e.type)
			else:
				var loot := creature_loot(e.type)
				for id in loot:
					add_or_drop(w, id, loot[id], e.x, e.y)
		else:
			var zi := _index_of(w.zombies, e)
			if zi >= 0:
				w.zombies.remove_at(zi)
				drop_loot(w, e, "zombie")
			elif _index_of(w.bats, e) >= 0:
				drop_loot(w, e, "bat")
		gain_xp(st, 8)
		save(w)
	else:
		e.x = e.x + w.aim.x * 12
		e.y = e.y + w.aim.y * 12


## game.js:470
static func damage_player(w: Dictionary, amount := 1) -> void:
	if w.invulnerable > 0 or w.death != null:
		return
	var st: Dictionary = w.state
	st.health = maxf(0, st.health - amount)
	w.invulnerable = 3.0 if _skill(st, "guardian") else 2.0
	w.damage_flash = 0.55
	_sound(w, "hurt")
	if st.health <= 0:
		begin_death(w)


## game.js:471
static func begin_death(w: Dictionary) -> void:
	w.death = {"time": 0.0, "restored": false}
	w.charge = null
	w.fishing = null
	w.state.player.walk = 0
	w.keys = {}


## game.js:472
static func update_death(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	w.death.time = w.death.time + dt
	if w.death.time >= 1 and not w.death.restored:
		w.death.restored = true
		st.player.x = BASE.x
		st.player.y = BASE.y + 64
		st.inCave = false
		st.interior = null
		st.boatId = null
		st.health = max_health(st)
		st.hunger = 100
		st.thirst = 100
		st.day = st.day + 1
		st.time = 0
		w.zombies.clear()
		reset_hostiles_after_defeat(st, w.animals)
		w.invulnerable = 3.0
		move_alien_scene(w)
		save(w)
	if w.death.time >= 2.7:
		w.death = null
		_notify(w, MSG_MORNING)


## game.js:473
static func spawn_zombies(w: Dictionary) -> void:
	w.zombies.clear()
	var p: Dictionary = w.state.player
	for i in 4:
		var a := i * PI / 2
		var x := maxf(70, minf(WORLD_W * TILE - 70, p.x + cos(a) * 260))
		var y := maxf(80, minf(WORLD_H * TILE - 70, p.y + sin(a) * 260))
		if not w.terrain.water(x, y):
			w.zombies.append({"x": x, "y": y, "hp": 2, "hit": 0})


# ---------- game.js: eating, drinking, resting, the house order ----------

## game.js:420, R or pad LT.
static func eat(w: Dictionary) -> void:
	if not w.started or w.death != null:
		return
	var st: Dictionary = w.state
	var food := ""
	for k in EAT_ORDER:
		if st.inventory.get(k, 0) > 0:
			food = k
			break
	if food == "":
		_notify(w, MSG_NO_FOOD)
		return
	if st.hunger >= 100 and st.health >= max_health(st):
		return
	var v: Array = FOOD_VALUES[food]
	st.inventory[food] = st.inventory[food] - 1
	st.hunger = minf(100.0, st.hunger + v[0])
	st.health = minf(max_health(st), st.health + v[1])
	_sound(w, "eat")
	_notify(w, MSG_ATE % [str(w.names.get(food, food)), v[0]])
	save(w)


## game.js:63 useBagItem: Use on a food or water stack in the bag. The bag stays
## open; the feedback line is returned and kept in w.bag_feedback.
static func use_bag_item(w: Dictionary, id: String) -> String:
	var st: Dictionary = w.state
	var result := use_inventory_item(st, id)
	var feedback: String
	if result.ok:
		if id == "water":
			feedback = BAG_DRANK + " +" + _js_number(result.thirst) + "% \u00b7 " + BAG_HEAT + " " + str(ceili(st.heat)) + "%"
		else:
			feedback = BAG_USED + " " + str(w.names.get(id, id))
	else:
		feedback = BAG_NOT_NEEDED
	w.bag_feedback = feedback
	if result.ok:
		_sound(w, "eat")
		save(w)
	open_modal(w, "bag")
	return feedback


## How JavaScript writes a number in a string: no ".0" on whole numbers.
static func _js_number(v: float) -> String:
	if v == floor(v) and absf(v) < 1e15:
		return str(int(v))
	return str(v)


## game.js:808: the camp rest spot (game.js:626) and the bed (game.js:634).
static func sleep_until_morning(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.worldAge = st.worldAge + (360 - st.time)
	st.day = st.day + 1
	st.time = 0
	st.nightsSurvived = st.get("nightsSurvived", 0) + 1
	st.health = max_health(st)
	st.hunger = maxf(25.0, st.hunger)
	st.thirst = maxf(50.0, st.thirst)
	w.zombies.clear()
	var ready := finish_house_order(w)
	# regrowResources (model.js:152) runs here; resources are not part of this package.
	save(w)
	_notify(w, MSG_HOUSE_READY if ready else MSG_GOOD_MORNING)


## game.js:811. clearHomeSpace (game.js:810) marks resources on the plot as
## removed; resources are not part of this package.
static func finish_house_order(w: Dictionary) -> bool:
	if complete_house(w.state):
		_sound(w, "build")
		_notify(w, MSG_HOUSE_READY)
		save(w)
		return true
	return false


## E and pad A. A stand-in for interact() (game.js:418) with one target: within
## 35 px of the camp rest spot Simm rests until morning (extraInteract,
## game.js:626). Anywhere else it only logs "interact". The real target choice
## is GAME-004B.
static func interact(w: Dictionary) -> void:
	var p: Dictionary = w.state.player
	if is_outside(w) and hypot(p.x - CAMP_REST.x, p.y - CAMP_REST.y) < CAMP_REST_REACH:
		sleep_until_morning(w)
	else:
		_log(w, "interact")


# ---------- game.js: actions ----------

## game.js:400
static func begin_action(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null:
		return
	if w.build_type != null:
		return
	var id := tool_id(w)
	if id == "bow":
		if w.charge == null:
			w.charge = {"time": 0.0}
	elif id == "rod":
		_log(w, "fishing")
	else:
		attack(w)


## game.js:401
static func end_action(w: Dictionary) -> void:
	if w.charge != null and not w.paused and w.death == null:
		var st: Dictionary = w.state
		var stats := bow_stats(st, w.charge.time)
		var p: Dictionary = st.player
		w.arrows.append({"x": p.x + w.aim.x * 16, "y": p.y - 10 + w.aim.y * 16, "vx": w.aim.x * stats.speed,
			"vy": w.aim.y * stats.speed, "remaining": stats.range, "damage": stats.damage, "inCave": st.get("inCave", false)})
		st.arrowsFired = st.get("arrowsFired", 0) + 1
		st.lastShot = {"power": stats.power, "range": stats.range}
		_sound(w, "arrow")
		w.action_cooldown = 0.25
	w.charge = null


## game.js:402-412
static func attack(w: Dictionary) -> void:
	if w.action_cooldown > 0:
		return
	w.action_cooldown = 0.35
	var st: Dictionary = w.state
	st.player.swing = 0.2
	_sound(w, "swing")
	var p: Dictionary = st.player
	if tool_id(w) == "axe" and is_outside(w):
		var wall = null
		var best := INF
		for b in st.buildings:
			if b.type != "wall":
				continue
			var d := hypot((b.x + 0.5) * TILE - p.x, (b.y + 0.5) * TILE - p.y)
			if d < 53 and d < best:
				best = d
				wall = b
		if wall != null:
			wall.hp = wall.get("hp", 3) - 1
			if wall.hp <= 0:
				st.buildings.remove_at(_index_of(st.buildings, wall))
				var n := int(floor(wall.get("paidWood", 2) / 2.0))
				if n:
					st.drops.append({"id": "wood", "amount": n, "x": (wall.x + 0.5) * TILE, "y": (wall.y + 0.5) * TILE,
						"inCave": false, "expires": st.worldAge + 600})
				_notify(w, MSG_WALL)
				save(w)
			return
	var entities := _scene_entities(w)
	var target = null
	var best_d := INF
	for e in entities:
		var d := hypot(e.x - p.x, e.y - p.y)
		if d < 52 and d < best_d:
			best_d = d
			target = e
	if target != null:
		var dmg := 1.0 + _skill(st, "combat") + (1.0 if tool_id(w) == "axe" and _gear(st, "axe") else 0.0)
		hit_entity(w, target, dmg)
		return
	# game.js:412 then collects a resource in front of Simm; resources are not part of this package.


## The creatures a swing can reach in the current scene (game.js:409).
static func _scene_entities(w: Dictionary) -> Array:
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return []
	if _in_cave(st):
		var out := []
		for b in w.bats:
			if b.hp > 0 and _entity_cave_kind(b) == _cave_kind(st):
				out.append(b)
		return out
	return w.zombies + w.animals


# ---------- game.js: creatures ----------

## game.js:469
static func scared_by_fire(w: Dictionary, x: float, y: float):
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	if tool_id(w) == "torch" and hypot(x - p.x, y - p.y) < 110:
		return {"x": p.x, "y": p.y}
	if not _in_cave(st):
		for b in st.buildings:
			if b.type == "fire" and b.get("fuel", 0) > 0:
				var f := {"x": (b.x + 0.5) * TILE, "y": (b.y + 0.5) * TILE}
				if hypot(x - f.x, y - f.y) < 150:
					return f
	return null


## game.js:474
static func slowed(w: Dictionary, e: Dictionary) -> bool:
	var st: Dictionary = w.state
	if not (st.get("alienFriend", false) and st.get("alienFollowing", false)):
		return false
	var a = st.get("alien", null)
	if a == null or bool(a.get("inCave", false)) != _in_cave(st):
		return false
	return hypot(e.x - a.x, e.y - a.y) < (160 if _skill(st, "frost") else 100)


## game.js:475
static func move_enemy(w: Dictionary, e: Dictionary, dt: float, speed: float, sheltered := false) -> void:
	var st: Dictionary = w.state
	var fire = scared_by_fire(w, e.x, e.y)
	var p: Dictionary = st.player
	var dx: float = (e.x - fire.x) if fire != null else (p.x - e.x)
	var dy: float = (e.y - fire.y) if fire != null else (p.y - e.y)
	var n := hypot(dx, dy)
	if n == 0.0:
		n = 1.0
	e.slowed = slowed(w, e)
	if fire != null or not sheltered:
		var v: float = 55.0 if fire != null else speed * (maxf(0.25, 0.6 - 0.08 * _skill(st, "star")) if e.slowed else 1.0)
		var nx: float = e.x + dx / n * v * dt
		var ny: float = e.y + dy / n * v * dt
		if not blocked(w, nx, e.y, true):
			e.x = nx
		if not blocked(w, e.x, ny, true):
			e.y = ny
		if fire == null and n < 25:
			damage_player(w)


## game.js:641-647
static func update_predator(w: Dictionary, a: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	if a.get("calmUntil", 0) > st.worldAge:
		return
	var p: Dictionary = st.player
	var peace: bool = st.effects.get("peace", 0) > 0 and a.type != "skeleton"
	var intent := predator_intent(a, p, peace)
	var target: Dictionary = p if intent == "chase" else {"x": a.homeX, "y": a.homeY}
	if a.type == "skeleton" or a.type == "troll":
		var d := hypot(a.x - p.x, a.y - p.y)
		if d < 210:
			move_enemy(w, a, dt, 29, w.terrain.is_sheltered(w))
			return
	var dx: float = target.x - a.x
	var dy: float = target.y - a.y
	var n := hypot(dx, dy)
	if n == 0.0:
		n = 1.0
	a.slowed = slowed(w, a)
	var speed: float = (73.0 if a.type == "wolf" else 55.0) if intent == "chase" else 22.0
	speed *= 0.45 if a.slowed else 1.0
	if n > 10:
		var nx: float = a.x + dx / n * speed * dt
		var ny: float = a.y + dy / n * speed * dt
		if not blocked(w, nx, a.y, true, false):
			a.x = nx
		if not blocked(w, a.x, ny, true, false):
			a.y = ny
		a.step = a.get("step", 0) + dt * 8
	if intent == "chase" and n < 26 and not w.terrain.is_sheltered(w) and not peace:
		damage_player(w)


## game.js:74-81
static func respawn_wildlife(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var i: int = st.wildlifeReturns.size() - 1
	while i >= 0:
		var r: Dictionary = st.wildlifeReturns[i]
		if st.worldAge < r.at:
			i -= 1
			continue
		var a: Dictionary = r.animal.duplicate(true)
		a.x = r.animal.get("homeX", r.animal.x) if r.animal.get("homeX", null) != null else r.animal.x
		a.y = r.animal.get("homeY", r.animal.y) if r.animal.get("homeY", null) != null else r.animal.y
		var home := {"x": a.x, "y": a.y}
		var region: String = w.terrain.biome_at(a.x, a.y)
		var points := [home]
		var radius := 64
		while radius <= 192:
			for angle in 8:
				points.append({"x": home.x + cos(angle * PI / 4) * radius, "y": home.y + sin(angle * PI / 4) * radius})
			radius += 64
		var free = null
		for q in points:
			if q.x >= 64 and q.y >= 70 and q.x < WORLD_W * 32 - 64 and q.y < WORLD_H * 32 - 64 and not w.terrain.water(q.x, q.y) \
					and w.terrain.biome_at(q.x, q.y) == region and not _building_near(st, q, 55):
				free = q
				break
		if free == null:
			i -= 1
			continue
		a.x = free.x
		a.y = free.y
		a.hp = creature_health(a.type)
		a.chasing = false
		w.animals.append(a)
		st.wildlifeReturns.remove_at(i)
		i -= 1


static func _building_near(st: Dictionary, q: Dictionary, r: float) -> bool:
	for b in st.buildings:
		if hypot((b.x + 0.5) * 32 - q.x, (b.y + 0.5) * 32 - q.y) < r:
			return true
	return false


## game.js:393
static func move_alien_scene(w: Dictionary) -> void:
	var st: Dictionary = w.state
	if st.get("alienFriend", false) and st.get("alienFollowing", false):
		st.alien.inCave = st.get("inCave", false)
		st.alien.x = st.player.x + 35
		st.alien.y = st.player.y + 20


## game.js:476
static func update_alien(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	if not st.get("alienFriend", false) or st.get("interior", null) != null:
		return
	var a: Dictionary = st.alien
	if st.get("alienFollowing", false) and bool(a.get("inCave", false)) == _in_cave(st):
		var dx: float = st.player.x - w.aim.x * 28 - a.x
		var dy: float = st.player.y - w.aim.y * 28 - a.y
		var n := hypot(dx, dy)
		if n > 10:
			var step := minf(n, 105 * dt)
			var nx: float = a.x + dx / n * step
			var ny: float = a.y + dy / n * step
			if not blocked(w, nx, a.y, false, a.get("inCave", false)):
				a.x = nx
			if not blocked(w, a.x, ny, false, a.get("inCave", false)):
				a.y = ny
	elif not a.get("inCave", false):
		var at_nest := false
		for b in st.buildings:
			if b.type == "nest" and hypot((b.x + 0.5) * TILE - a.x, (b.y + 0.5) * TILE - a.y) < 120:
				at_nest = true
				break
		if at_nest:
			st.alienWork = st.get("alienWork", 0) + dt
			if st.alienWork >= 35 / (1 + _skill(st, "star") * 0.5):
				st.alienWork = 0
				if add_or_drop(w, "berries", 4 if _skill(st, "helper") else 2, a.x, a.y):
					_notify(w, MSG_NEST)


## game.js:477
static func update_arrows(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	var i: int = w.arrows.size() - 1
	while i >= 0:
		var a: Dictionary = w.arrows[i]
		var distance := hypot(a.vx, a.vy) * dt
		var steps := maxi(1, ceili(distance / 7))
		var gone := false
		for j in steps:
			a.x = a.x + a.vx * dt / steps
			a.y = a.y + a.vy * dt / steps
			a.remaining = a.remaining - distance / steps
			if blocked(w, a.x, a.y, false, a.inCave):
				gone = true
				break
			var entities: Array
			if a.inCave:
				entities = []
				for b in w.bats:
					if b.hp > 0 and _entity_cave_kind(b) == _cave_kind(st):
						entities.append(b)
			else:
				entities = w.zombies + w.animals
			var hit = null
			for e in entities:
				if hypot(e.x - a.x, e.y - 10 - a.y) < 20:
					hit = e
					break
			if hit != null:
				hit_entity(w, hit, a.damage)
				gone = true
				break
		if gone or a.remaining <= 0:
			w.arrows.remove_at(i)
		i -= 1


# ---------- game.js: one frame ----------

## game.js:491-525. `pad` is what read_pad returned.
static func update(w: Dictionary, dt: float, pad: Dictionary) -> void:
	var st: Dictionary = w.state
	w.elapsed += dt
	tick_effects(st, dt)
	w.damage_flash = maxf(0.0, w.damage_flash - dt)
	w.invulnerable = maxf(0.0, w.invulnerable - dt)
	if not w.started or w.paused:
		return
	if w.death != null:
		update_death(w, dt)
		return
	if st.health <= 0:
		begin_death(w)
		return
	w.action_cooldown = maxf(0.0, w.action_cooldown - dt)
	var p: Dictionary = st.player
	var keys: Dictionary = w.keys
	var dx: float = (1.0 if keys.get("KeyD", false) or keys.get("ArrowRight", false) else 0.0) \
		- (1.0 if keys.get("KeyA", false) or keys.get("ArrowLeft", false) else 0.0) + pad.get("x", 0.0)
	var dy: float = (1.0 if keys.get("KeyS", false) or keys.get("ArrowDown", false) else 0.0) \
		- (1.0 if keys.get("KeyW", false) or keys.get("ArrowUp", false) else 0.0) + pad.get("y", 0.0)
	var n := hypot(dx, dy)
	if n > 0:
		if n > 1:
			dx /= n
			dy /= n
		var v := rotate_vector(dx, dy, -int(st.get("camera", 0)) if is_outside(w) else 0)
		dx = v.x
		dy = v.y
		var speed: float = (85.0 if st.get("boatId", null) != null else 105.0) * (1.5 if st.effects.get("speed", 0) > 0 else 1.0)
		var nx: float = p.x + dx * speed * dt
		var ny: float = p.y + dy * speed * dt
		var old_x: float = p.x
		var old_y: float = p.y
		if _step_ok(w, nx, p.y):
			p.x = nx
		if _step_ok(w, p.x, ny):
			p.y = ny
		if hypot(p.x - old_x, p.y - old_y) > 0.001:
			p.walk = p.get("walk", 0) + dt * 10
		else:
			p.walk = 0
		if dx:
			p.face = -1 if dx < 0 else 1
		p.facingY = dy
		if w.pointer == null and not pad.get("aimed", false) and w.charge == null:
			var length := hypot(dx, dy)
			w.aim = {"x": dx / length, "y": dy / length}
	else:
		p.walk = 0
	if p.get("swing", 0):
		p.swing = p.swing - dt
	if w.charge != null:
		w.charge.time = minf(1.5, w.charge.time + dt)
	if is_outside(w) and biome_at(p.x, p.y) == "volcano":
		var phase := eruption_phase(st.worldAge)
		if w.invulnerable <= 0 and (lava_at(p.x, p.y) or (phase == "erupting" and hypot(p.x - VOLCANO.x, p.y - VOLCANO.y) < 140)):
			damage_player(w)
			_notify(w, MSG_LAVA)
	if _in_cave(st) and st.get("caveKind", null) == "volcano":
		for t in VOLCANO_POOLS:
			if hypot(p.x - t[0] * 32, p.y - t[1] * 32) < 24:
				damage_player(w)
				break
	w.world_tick += dt
	if w.world_tick >= 1:
		w.world_tick = 0.0
		if is_outside(w) and not st.get("caveDiscovered", false) and hypot(p.x - CAVE.x, p.y - CAVE.y) < 160:
			st.caveDiscovered = true
			_notify(w, MSG_CAVE_FOUND)
			save(w)
		respawn_wildlife(w)
	if is_outside(w) and biome_at(p.x, p.y) == "desert":
		st.heat = minf(100.0, st.heat + dt * 2)
		st.thirst = maxf(0.0, st.thirst - dt * 0.8)
		if lake_water_near(st):
			st.thirst = minf(100.0, st.thirst + dt * 8)
		if st.thirst == 0:
			st.heatDamage = st.get("heatDamage", 0) + dt
			if st.heatDamage > 8:
				damage_player(w)
				st.heatDamage = 0
				_notify(w, MSG_HEAT)
	else:
		st.heat = maxf(0.0, st.get("heat", 0) - dt * 3)
	var was_night: bool = st.time >= 300
	advance_time(st, dt)
	finish_house_order(w)
	if not was_night and st.time >= 300:
		spawn_zombies(w)
		_notify(w, MSG_NIGHT)
	if was_night and st.time < 300:
		w.zombies.clear()
		st.nightsSurvived = st.get("nightsSurvived", 0) + 1
		gain_xp(st, 20)
		_notify(w, MSG_DAWN)
	if not st.get("meteorArrived", false) and (st.time > 55 or st.day > 1):
		st.meteorArrived = true
		w.meteor_fall = {"time": 0.0}
		_notify(w, MSG_METEOR)
		save(w)
	if st.hunger <= 0:
		st.starve = st.get("starve", 0) + dt
		if st.starve > 15:
			damage_player(w)
			st.starve = 0
			_notify(w, MSG_STARVE)
	if w.meteor_fall != null:
		w.meteor_fall.time += dt
		if w.meteor_fall.time >= 1.5:
			_sound(w, "crystal")
			w.meteor_fall = null
	update_alien(w, dt)
	if is_outside(w):
		for a in w.animals.duplicate():
			if _index_of(w.animals, a) < 0:
				continue
			if HOSTILE_TYPES.has(a.type):
				update_predator(w, a, dt)
				continue
			_update_passive(w, a, dt)
		var sheltered: bool = w.terrain.is_sheltered(w)
		if sheltered and not st.get("shelterFound", false):
			st.shelterFound = true
			gain_xp(st, 35)
			save(w)
			_notify(w, MSG_HOME)
		for z in w.zombies.duplicate():
			move_enemy(w, z, dt, 23, sheltered)
	elif _in_cave(st):
		var kind := _cave_kind(st)
		var live := []
		for b in w.bats:
			if b.hp > 0 and _entity_cave_kind(b) == kind:
				live.append(b)
		for b in live:
			move_enemy(w, b, dt, 17)
	for b in st.buildings:
		if b.type == "fire" or b.type == "furnace":
			b.fuel = maxf(0.0, b.get("fuel", 0) - dt)
	update_arrows(w, dt)
	for i in range(w.pickups.size() - 1, -1, -1):
		w.pickups[i].life -= dt
		if w.pickups[i].life <= 0:
			w.pickups.remove_at(i)
	w.autosave += dt
	if w.autosave > 10:
		save(w)
		w.autosave = 0.0


static func _step_ok(w: Dictionary, x: float, y: float) -> bool:
	# canStep (cliffs) is not part of this package: the arena is flat.
	return not blocked(w, x, y)


## game.js:515, a peaceful animal.
static func _update_passive(w: Dictionary, a: Dictionary, dt: float) -> void:
	var p: Dictionary = w.state.player
	a.timer = a.timer - dt
	var d := hypot(a.x - p.x, a.y - p.y)
	var fire = scared_by_fire(w, a.x, a.y)
	if fire != null or d < 100:
		var from: Dictionary = fire if fire != null else p
		a.dir = atan2(a.y - from.y, a.x - from.x)
		a.timer = 0.4
	elif a.timer < 0:
		a.dir = rand(w) * 6.28
		a.timer = 2 + rand(w) * 4
	var speed := 52.0 if fire != null or d < 100 else 9.0
	var nx: float = a.x + cos(a.dir) * speed * dt
	var ny: float = a.y + sin(a.dir) * speed * dt
	var t: Object = w.terrain
	if not blocked(w, nx, ny, false, false) and not t.water(nx - 8, ny) and not t.water(nx + 8, ny) \
			and not t.water(nx, ny - 6) and not t.water(nx, ny + 6):
		a.x = nx
		a.y = ny
		a.step = a.get("step", 0) + dt * 8
	else:
		a.dir = a.dir + 2


# ---------- game.js: input ----------

## game.js:525-533, a key going down. `repeat` is the browser's KeyboardEvent.repeat.
static func key_down(w: Dictionary, code: String, repeat := false) -> void:
	if repeat:
		return
	w.keys[code] = true
	if w.paused:
		if code == "Escape":
			close_modal(w)
		return
	if code == "Escape":
		if w.build_type != null:
			w.build_type = null
		elif w.started:
			open_modal(w, "pause")
		return
	if not w.started:
		if code == "Enter":
			start(w)
		return
	if w.death != null:
		return
	if code.begins_with("Digit") and code.length() == 6 and "123456".contains(code.substr(5)):
		select_tool(w, int(code.substr(5)) - 1)
		return
	match code:
		"KeyE":
			interact(w)
		"Space":
			begin_action(w)
		"KeyR":
			eat(w)
		"KeyC", "KeyK", "KeyI", "KeyJ":
			open_modal(w, "bag")
		"KeyB":
			open_modal(w, "build")
		"KeyT":
			_log(w, "alien")
		"KeyF":
			_log(w, "jump")


## game.js:534
static func key_up(w: Dictionary, code: String) -> void:
	w.keys[code] = false
	if code == "Space":
		w.whale_held = false
		end_action(w)


## game.js:542-576. `pad` is null when no pad is connected, else
## {"buttons": Array of pressed button indices, "axes": [lx, ly, rx, ry]}.
## Returns the stick movement {x, y, aimed} that update() reads.
static func read_pad(w: Dictionary, pad, now_ms: float) -> Dictionary:
	var pad_dt := minf(0.05, (now_ms - w.pad_read_at) / 1000.0)
	w.pad_read_at = now_ms
	if pad == null:
		w.pad_previous = {}
		return {"x": 0.0, "y": 0.0, "aimed": false}
	var buttons: Array = pad.get("buttons", [])
	var axes: Array = pad.get("axes", [0, 0, 0, 0])
	var prev: Dictionary = w.pad_previous
	var down := func(i: int) -> bool: return buttons.has(i)
	var pressed := func(i: int) -> bool: return buttons.has(i) and not prev.get(i, false)
	var released := func(i: int) -> bool: return not buttons.has(i) and prev.get(i, false)
	var lx: float = axes[0]
	var ly: float = axes[1]
	var ax: float = axes[2]
	var ay: float = axes[3]
	if not w.assets_ready:
		_remember_pad(w, buttons)
		return {"x": 0.0, "y": 0.0, "aimed": false}
	if w.paused:
		w.whale_held = down.call(7) or w.keys.get("Space", false)
		if pressed.call(1) or pressed.call(9):
			close_modal(w)
		# Menu focus, tabs and scrolling (game.js:553-563) change nothing in play.
	elif not w.started:
		if pressed.call(0):
			start(w)
	elif w.death == null:
		if w.build_type == null and pressed.call(0):
			interact(w)
		if pressed.call(2):
			begin_action(w)
			if tool_id(w) == "bow":
				end_action(w)
		if pressed.call(3):
			w.input_mode = "pad"
			open_modal(w, "build")
		if pressed.call(8):
			w.input_mode = "pad"
			open_modal(w, "bag")
		if pressed.call(9):
			open_modal(w, "pause")
		if w.build_type == null and pressed.call(12):
			open_modal(w, "bag")
		if pressed.call(1):
			_log(w, "alien")
		if pressed.call(4):
			cycle_tool(w, -1)
		if pressed.call(5):
			cycle_tool(w, 1)
		if pressed.call(6):
			eat(w)
		if pressed.call(7) and w.build_type == null:
			begin_action(w)
		if released.call(7) and w.build_type == null:
			end_action(w)
	_remember_pad(w, buttons)
	var zooming: bool = down.call(11) and not w.paused and w.build_type == null
	var aimed: bool = not zooming and hypot(ax, ay) > 0.2
	if aimed and not w.paused and w.build_type == null:
		var n := hypot(ax, ay)
		w.aim = rotate_vector(ax / n, ay / n, -int(w.state.get("camera", 0)) if is_outside(w) else 0)
		if absf(w.aim.x) > 0.15:
			w.state.player.face = -1 if w.aim.x < 0 else 1
		w.pointer = null
	if absf(lx) > PAD_DEADZONE or absf(ly) > PAD_DEADZONE:
		w.pointer = null
		w.input_mode = "pad"
	return {"x": lx if absf(lx) > PAD_DEADZONE else 0.0, "y": ly if absf(ly) > PAD_DEADZONE else 0.0, "aimed": aimed}


static func _remember_pad(w: Dictionary, buttons: Array) -> void:
	var prev := {}
	for i in 17:
		prev[i] = buttons.has(i)
	w.pad_previous = prev


## game.js:882 frame(): read the pad, then update unless paused.
static func frame(w: Dictionary, dt: float, pad, now_ms: float) -> void:
	var stick := read_pad(w, pad, now_ms)
	if not w.paused and w.started and w.assets_ready:
		update(w, dt, stick)
