## GAME-007 first slice: loading a browser 0.6 save.
##
## A portable copy of what browser 0.6 does with the text stored under
## 'simm-save-v1' when the page loads: the load guard and its merges
## (src/game.js:33-43), migrateWorld for saves of versions 1 to 6
## (src/model.js:233-237 with homeState and homePlotOccupied at :257-259) and the
## two version steps for animals (src/game.js:97-105). Each function names the
## lines it copies.
##
## The values are JSON values as Godot parses them (numbers are floats). Where
## 0.6 relies on JavaScript rules (truthiness, `||`, `??`, `===`), the helpers
## below follow those rules, so a broken save is kept or refused exactly as 0.6
## keeps or refuses it, including a save that throws half-way through the guard.
##
## No scene, no input, no files: the caller passes the stored text, the fresh
## state, Simm's start point and a terrain with water(x, y) and height_at(x, y)
## (fixtures/real_terrain.gd is the 0.6 terrain).
extends RefCounted

const TILE := 32
const SEA_X := 164                      # model.js:1 WORLD.seaX
const SAVE_KEY := "simm-save-v1"
const SAVE_VERSION := 6                 # game.js:124
## model.js:257
const DEFAULT_HOME := {"level": 0, "x": 24, "y": 33, "order": null}
## model.js:234, tried in this order after the three named plots
const FIRST_CANDIDATES := [[38, 35], [26, 40], [40, 40]]
## game.js:97, the predators of a new game
const START_HOSTILES := [["wolf", 24, 22], ["wolf", 40, 32], ["bear", 39, 12], ["skeleton", 49, 12], ["skeleton", 52, 8]]
## game.js:100, the animals of the 0.5 regions
const EXPANDED := [["fox", 42, 45], ["fox", 58, 48], ["snowHare", 66, 18], ["snowHare", 77, 12], ["arcticFox", 86, 18],
	["polarBear", 84, 10], ["ibex", 62, 12], ["ibex", 93, 13], ["troll", 72, 20], ["troll", 90, 9], ["jaguar", 43, 77], ["fox", 15, 68]]
## model.js creatureHealth
const CREATURE_HEALTH := {"rabbit": 1, "snowHare": 1, "deer": 3, "ibex": 3, "fox": 2, "arcticFox": 2, "wolf": 4, "bear": 7,
	"polarBear": 8, "skeleton": 4, "troll": 4, "jaguar": 5}
## model.js hostileTypes
const HOSTILE_TYPES := ["wolf", "bear", "skeleton", "polarBear", "troll", "jaguar"]
## game.js:103, the kinds a saved animal list may hold
const KEPT_TYPES := ["rabbit", "deer", "fox", "snowHare", "arcticFox", "ibex", "wolf", "bear", "skeleton", "polarBear", "troll", "jaguar"]


# ---------- JavaScript rules the 0.6 code relies on ----------

static func js_truthy(v) -> bool:
	match typeof(v):
		TYPE_NIL:
			return false
		TYPE_BOOL:
			return v
		TYPE_INT, TYPE_FLOAT:
			return float(v) != 0.0 and not is_nan(float(v))
		TYPE_STRING:
			return v != ""
	return true


## a || b
static func js_or(v, fallback):
	return v if js_truthy(v) else fallback


## Number.isFinite(v)
static func is_finite_number(v) -> bool:
	return (typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT) and is_finite(float(v))


static func _is_number(v) -> bool:
	return typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT


## String(n) for the numbers a save holds: 104 prints as "104", 104.5 as "104.5".
static func js_number_text(v) -> String:
	if _is_number(v) and float(v) == floorf(float(v)) and absf(float(v)) < 1e15:
		return str(int(v))
	return str(v)


## {...a, ...b} for the two merges at game.js:37-38: own keys of a plain object,
## index keys of a list or of a string, nothing for other values.
static func js_spread_into(target: Dictionary, v) -> void:
	if v is Dictionary:
		for k in v:
			target[k] = v[k]
	elif v is Array:
		for i in v.size():
			target[str(i)] = v[i]
	elif v is String:
		for i in v.length():
			target[str(i)] = v[i]


# ---------- The load guard, game.js:33-43 ----------

## Returns {save_found, save_version, state, threw}. 'state' is what 0.6 holds
## after the guard: the fresh state with Simm at the start point, or the merged
## save. 'threw' names the step that threw inside the guard ("" when none); 0.6
## catches it silently, keeps whatever was merged before it and reports no save.
static func load_save(raw, fresh: Dictionary, start_player: Dictionary, terrain) -> Dictionary:
	# game.js:30-32
	var state := fresh.duplicate(true)
	state["player"] = start_player.duplicate(true)
	var out := {"save_found": false, "save_version": SAVE_VERSION, "state": state, "threw": ""}
	# localStorage.getItem(...)||'null'
	var text: String = raw if (raw is String and raw != "") else "null"
	var parser := JSON.new()
	if parser.parse(text) != OK:
		out.threw = "JSON.parse"
		return out
	var saved = parser.data
	# saved?.state?.inventory && Number.isFinite(saved.state.player?.x)
	if not (saved is Dictionary and saved.get("state") is Dictionary):
		return out
	var st: Dictionary = saved.state
	if not js_truthy(st.get("inventory")):
		return out
	if not (st.get("player") is Dictionary and is_finite_number(st.player.get("x"))):
		return out
	var version = js_or(saved.get("version"), 1)
	out.save_version = version
	# Object.assign(state, saved.state)
	for k in st:
		state[k] = st[k]
	var inventory := {}
	js_spread_into(inventory, fresh.inventory)
	js_spread_into(inventory, st.inventory)
	state["inventory"] = inventory
	var skills := {}
	js_spread_into(skills, fresh.skills)
	js_spread_into(skills, st.get("skills"))
	state["skills"] = skills
	state["drops"] = js_or(state.get("drops"), [])
	state["stumpsRemoved"] = js_or(state.get("stumpsRemoved"), [])
	if state.get("alienFollowing") == null:
		state["alienFollowing"] = true
	var camera := float(js_or(state.get("camera"), 0))
	state["camera"] = fmod(fmod(camera, 4.0) + 4.0, 4.0)
	state["jump"] = 0
	var threw := migrate_world(state, version, terrain)
	if threw != "":
		out.threw = threw
		return out
	out.save_found = true
	return out


# ---------- migrateWorld, model.js:233-237 ----------

## model.js:258
static func home_plot_tile(s: Dictionary, x, y) -> bool:
	var h: Dictionary = s.home
	return x >= h.x - 2 and x <= h.x + 2 and y >= h.y - 3 and y <= h.y + 1


## model.js:259
static func home_plot_occupied(s: Dictionary) -> bool:
	for b in s.buildings:
		if home_plot_tile(s, b.x, b.y):
			return true
	return false


## model.js:234, the plots tried when an old save's home plot is built over.
static func home_candidates() -> Array:
	var out := FIRST_CANDIDATES.duplicate(true)
	for y in range(22, 46, 3):
		for x in range(20, 45, 3):
			out.append([x, y])
	return out


## Dry and flat: no water and height 0 at nine points of the plot.
static func plot_dry_and_flat(terrain, x: int, y: int) -> bool:
	for dx in [-2, 0, 2]:
		for dy in [-3, 0, 1]:
			var px: float = (x + dx + 0.5) * TILE
			var py: float = (y + dy + 0.5) * TILE
			if terrain.water(px, py) or terrain.height_at(px, py) != 0:
				return false
	return true


static func _boat_key(b) -> String:
	if b is Dictionary:
		if js_truthy(b.get("id")):
			return str(b.id)
		return "boat:" + js_number_text(b.get("x")) + ":" + js_number_text(b.get("y"))
	return ""


## Changes s in place as 0.6 does. Returns "" or the step that throws in 0.6
## (a buildings value that is not a list); the changes made before it stay.
static func migrate_world(s: Dictionary, version, terrain) -> String:
	var old := _is_number(version) and float(version) < 6
	s["worldVersion"] = 6
	# homeState(s): s.home ??= {...}
	if s.get("home") == null:
		s["home"] = DEFAULT_HOME.duplicate(true)
	var home = s.home
	var level_zero: bool = home is Dictionary and _is_number(home.get("level")) and float(home.level) == 0.0
	if old and level_zero:
		if not (s.get("buildings") is Array):
			return "homePlotOccupied: buildings is not a list"
		if home_plot_occupied(s):
			for c in home_candidates():
				if not plot_dry_and_flat(terrain, c[0], c[1]):
					continue
				home["x"] = c[0]
				home["y"] = c[1]
				if not home_plot_occupied(s):
					break
	if s.get("caveKind") == null:
		s["caveKind"] = "forest" if js_truthy(s.get("inCave")) else null
	s["caveDiscovered"] = js_truthy(s.get("caveDiscovered")) or js_truthy(s.get("crystalFound"))
	if s.get("rainbow") == null:
		s["rainbow"] = null
	if s.get("rainbowCheckedDay") == null:
		s["rainbowCheckedDay"] = 0
	if old and js_truthy(s.get("boatId")):
		if not (s.get("buildings") is Array):
			return "boat: buildings is not a list"
		var boat = null
		for b in s.buildings:
			if _boat_key(b) == str(s.boatId):
				boat = b
				break
		s.player["x"] = (SEA_X + 1.5) * TILE
		s.player["y"] = 50.5 * TILE
		if boat != null:
			boat["x"] = SEA_X + 1
			boat["y"] = 50
	if not (s.get("buildings") is Array):
		return "boats: buildings is not a list"
	for b in s.buildings:
		if old and b is Dictionary and b.get("type") == "boat" and _is_number(b.get("x")) and b.x >= 58 and b.x < SEA_X:
			b["x"] = SEA_X + 1
			b["y"] = 50
	return ""


# ---------- Animals, game.js:97-105 ----------

## game.js:97-102: the animals of a new game. random_animals stands for the 14
## rabbits and deer of game.js:92-96 (a seeded random walk over the forest
## layout, not copied here); pass [] to leave them out.
static func start_animals(random_animals: Array = []) -> Array:
	var out := []
	for a in random_animals:
		var c: Dictionary = a.duplicate(true)
		if c.get("homeX") == null:
			c["homeX"] = c.x
		if c.get("homeY") == null:
			c["homeY"] = c.y
		out.append(c)
	for h in START_HOSTILES:
		out.append({"type": h[0], "x": h[1] * TILE, "y": h[2] * TILE, "homeX": h[1] * TILE, "homeY": h[2] * TILE,
			"hp": 7 if h[0] == "bear" else 4, "dir": 0, "timer": 1, "step": 0})
	out.append_array(expanded_animals())
	return out


## game.js:100
static func expanded_animals() -> Array:
	var out := []
	for e in EXPANDED:
		var x: int = e[1] * TILE + 16
		var y: int = e[2] * TILE + 16
		out.append({"type": e[0], "x": x, "y": y, "homeX": x, "homeY": y, "hp": CREATURE_HEALTH[e[0]], "dir": 0, "timer": 1, "step": 0})
	return out


## game.js:103-105: the live animal list after a load. 'initial' is
## start_animals(); save_version and save_found are what load_save returned
## (the steps run after a guard that threw, too).
static func animals_after_load(state: Dictionary, save_version, save_found: bool, initial: Array, terrain) -> Array:
	var animals := []
	for a in initial:
		animals.append(a.duplicate(true))
	var saved_list = state.get("wildlife")
	if saved_list is Array:
		animals = []
		for a in saved_list:
			if a is Dictionary and is_finite_number(a.get("x")) and is_finite_number(a.get("y")) and a.get("type") in KEPT_TYPES and not terrain.water(a.x, a.y):
				animals.append(a.duplicate(true))
	var version_number := float(save_version) if _is_number(save_version) else 6.0
	if version_number < 4 and saved_list is Array:
		for a in initial:
			if a.type in HOSTILE_TYPES:
				animals.append(a.duplicate(true))
	if save_found and version_number < 5:
		animals.append_array(expanded_animals())
	return animals


# ---------- Writing, game.js:124 ----------

## The text save() writes: the state with the animal list and two empty
## resource lists (every tree and stone standing, as at a new game). The tests
## compare its JSON value with 0.6's; the text is not byte for byte the same
## (Godot writes 992 as 992.0).
static func save_text(state: Dictionary, animals: Array, depleted: Array = [], stumps_removed: Array = []) -> String:
	var s := state.duplicate(true)
	s["wildlife"] = animals.duplicate(true)
	s["depleted"] = depleted.duplicate()
	s["stumpsRemoved"] = stumps_removed.duplicate()
	state["wildlife"] = s.wildlife.duplicate(true)
	state["depleted"] = s.depleted.duplicate()
	state["stumpsRemoved"] = s.stumpsRemoved.duplicate()
	# Full precision and keys in their own order, as JSON.stringify writes them in 0.6.
	return JSON.stringify({"version": SAVE_VERSION, "state": s}, "", false, true)
