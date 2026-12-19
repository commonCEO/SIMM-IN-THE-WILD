## GAME-004E: browser 0.6 Nups as portable Godot 4 GDScript.
##
## Static functions over one in-memory world Dictionary `w` that holds the saved
## `state` and the browser module-scope variables Nups depends on
## (src/game.js:26-52): started, paused, the open menu, build mode, the action
## cooldown, the aim, the defeat overlay, the meteor fall, the autosave timer,
## the pad's previous buttons and the in-memory save string.
##
## Each function copies one browser function or statement; the line it copies
## is named above it. Numbers, order of checks and frame order follow 0.6
## exactly, including the behaviour the README lists as possible problems.
## Nothing here reads files, the scene tree or the clock.
##
## Simm's own movement is not here (GAME-004 and GAME-004D). A frame is:
##   read_pad(w, pad)        game.js:542, the Nups buttons
##   move Simm and set w.aim (only when can_update(w) and not defeated)
##   step(w, dt)             the Nups part of update(), game.js:491-523
## Keys go to key_down(w, code, repeat). Scene changes are enter_cave,
## exit_cave, enter_house and leave_house. save(w) and reload_page(w) cover the save.
## Target choice (game.js:354-391) is here too, because E and pad A go through
## it: get_target(w) offers the candidates and keeps w.target_lock, step()
## refreshes w.target each frame as the HUD does, and interact(w) acts on it.
##
## Injected by the caller:
##   w.terrain  an Object with blocked(w, x, y, enemy, in_cave) -> bool and
##              height_at(x, y) -> int. fixtures/arena.gd is the test terrain.
##   w.names    item id -> display name, for the full-bag toast.
##   w.item_ids every inventory id, so a fresh state has the same bag keys.
##   w.resources trees, rocks and bushes as {type, x, y, alive, inCave}; the
##              browser keeps them outside the save (game.js:51). Empty here
##              unless a caller adds some.
##   w.tool     the selected tool's index in TOOLS.
## Events go to w.log as strings: "sound:<id>", "notify:<text>", "save",
## "menu:<kind>", "jump", "place:<type>", "collect:<type>", "rest",
## "target:<kind>".
extends RefCounted

const TILE := 32
const BASE := Vector2i(31 * 32, 29 * 32)          # game.js:27
const METEOR := Vector2i(45 * 32, 27 * 32)        # game.js:27
const CAVE := Vector2i(65 * 32, 29 * 32)          # model.js:1 WORLD.cave
const VOLCANO := Vector2i(132 * 32, 112 * 32)     # model.js:1 WORLD.volcano
const DUNGEON_SPAWN := Vector2i(32 * 32, 29 * 32) # model.js:245
const STACK_SIZE := 20                            # model.js:3
const DROP_LIFETIME := 600                        # game.js:345

const METEOR_TIME := 55.0        # game.js:509: lands when time > 55 or day > 1
const METEOR_FALL := 1.5         # game.js:512
const GREET_OFFSET := 30         # game.js:375: Nups stands at meteor + (30, 30)
const GREET_RANGE := 55.0        # game.js:375, strict
const GREET_STAR := 6            # game.js:391
const GREET_XP := 35             # game.js:391
const CALL_RANGE := 95.0         # game.js:397, strict, same inCave only
const FOLLOW_BEHIND := 28.0      # game.js:476: target = Simm - aim * 28
const FOLLOW_SPEED := 105.0      # game.js:476, px per second
const FOLLOW_STOP := 10.0        # game.js:476: moves only while farther than 10
const SCENE_DX := 35             # game.js:393: Nups lands at Simm + (35, 20)
const SCENE_DY := 20
const LOAD_DY := 25              # game.js:122: a missing record is made at Simm + (35, 25)
const NEST_RANGE := 120.0        # game.js:476, strict, nest centre to Nups
const NEST_PERIOD := 35.0        # game.js:476: 35 / (1 + star * 0.5) seconds
const NEST_STAR_STEP := 0.5
const NEST_BERRIES := 2          # game.js:476
const HELPER_BERRIES := 4        # game.js:476 with the Usin abiline skill
const SLOW_RANGE := 100.0        # game.js:474
const FROST_SLOW_RANGE := 160.0  # game.js:474 with the Tahe-udu skill
const AUTOSAVE := 10.0           # game.js:522
const DEFEAT_RESTORE := 1.0      # game.js:472
const DEFEAT_END := 2.7          # game.js:472

const MSG_METEOR := "T\u00e4helangus ida pool! Sealt saabub v\u00e4ike k\u00fclaline."              # game.js:509
const MSG_FRIEND := "Nups on sinu s\u00f5ber! B / T k\u00e4sib tal oodata v\u00f5i kaasa tulla."      # game.js:391
const MSG_FIND_FIRST := "K\u00f5igepealt leia meteoriidiga saabunud Nups."                         # game.js:395
const MSG_WAIT := "Nups ootab siin. Mine tema juurde ja vajuta B / T, et ta kaasa kutsuda."         # game.js:396
const MSG_COME := "Nups tuleb sinuga kaasa ja aeglustab vastaseid."                                 # game.js:397
const MSG_TOO_FAR := "Nups ootab seal, kuhu ta j\u00e4tsid. Kutsu teda l\u00e4hedalt."              # game.js:398
const MSG_NEST := "Nups t\u00f5i baasi marju!"                                                      # game.js:476
const MSG_BAG_FULL := "%s j\u00e4i maha \u2014 seljakott on t\u00e4is."                             # game.js:345
const MSG_CAVE := "Uuri koopasaale. V\u00e4ljap\u00e4\u00e4s on valguskaare juures."                # game.js:389
const MSG_HOUSE := "Sinu kodu. Puhka voodis v\u00f5i sisusta tuba."                                # game.js:72
const MSG_MORNING := "Uus hommik. K\u00f5ik asjad on alles."                                         # game.js:472
const MSG_WELCOME_BACK := "Tere tagasi, Simm!"                                                       # game.js:125
const MSG_FIRST_START := "Karjon teab, kus koobas peitub. A / E suhtleb v\u00f5i h\u00fcppab. View / I avab men\u00fc\u00fc."  # game.js:125
const PAD_BUTTONS := 17

# Target choice, game.js:354-391 and model.js
const DUNGEON_CRYSTAL := Vector2i(56 * 32, 12 * 32)  # model.js:246
const WHALE := Vector2i(183 * 32, 64 * 32)          # model.js:1 WORLD.whale
const WHALE_RANGE := 240.0                           # game.js:361
## model.js:171-177: the six NPCs at their 0.6 places.
const NPCS := [
	{"id": "ranger", "x": 928, "y": 864}, {"id": "miner", "x": 1120, "y": 960},
	{"id": "trader", "x": 4992, "y": 2048}, {"id": "karjon", "x": 1280, "y": 832},
	{"id": "anyo", "x": 1792, "y": 896}, {"id": "diego", "x": 800, "y": 2880},
]
const TOOLS := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]  # model.js tools, in order
const MINE_TYPES := ["stone", "ironOre", "copperOre"]           # game.js:356
const AIM_WEIGHT := 4.0          # game.js:356: score = d - dot * 4
const TOOL_BONUS := 18.0         # game.js:356: matching tool, nothing else to talk to
const RESOURCE_PENALTY := 8.0    # game.js:356: a resource beside something to talk to
const LOCK_MARGIN := 2.0         # game.js:358: the held target stays while at most 2 worse
const COLLECT_COOLDOWN := 0.28   # game.js:383
const MSG_PICKED_UP := "Korjasid oma asjad \u00fcles."                                       # game.js:384
const MSG_BAG_FULL_SHORT := "Seljakott on t\u00e4is."                                        # game.js:384
const MSG_CRYSTAL := "Metsakristall leitud! Sinu esimene suur seiklus on tehtud."            # game.js:386
const MSG_NEED_TOOLS := "Koopasse minekuks vajad kirkat ja t\u00f5rvikut."                    # game.js:388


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


## The module-scope variables of game.js:26-52 that Nups reads, around a state.
static func new_world(state: Dictionary, terrain: Object, names: Dictionary, item_ids: Array) -> Dictionary:
	return {"state": state, "terrain": terrain, "names": names, "item_ids": item_ids, "log": [],
		"save_found": false, "assets_ready": true, "started": false, "paused": false, "menu_kind": null,
		"build_type": null, "action_cooldown": 0.0, "autosave": 0.0, "pad_previous": {},
		"aim": {"x": 1.0, "y": 0.0}, "death": null, "meteor_fall": null, "stored": null,
		"resources": [], "tool": 0, "target": null, "target_lock": null}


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


static func _log(w: Dictionary, line: String) -> void:
	w.log.append(line)


static func _notify(w: Dictionary, text: String) -> void:
	_log(w, "notify:" + text)


static func _sound(w: Dictionary, id: String) -> void:
	_log(w, "sound:" + id)


static func _skill(st: Dictionary, id: String) -> float:
	var v = st.skills.get(id, 0)
	return 0.0 if v == null else float(v)


static func _in_cave(st: Dictionary) -> bool:
	return bool(st.get("inCave", false))


static func _cave_kind(st: Dictionary) -> String:
	var k = st.get("caveKind", null)
	return "forest" if k == null or k == "" else str(k)


static func _friend(st: Dictionary) -> bool:
	return bool(st.get("alienFriend", false))


## state.alienFollowing as JavaScript reads it: a missing value is falsy.
static func _following(st: Dictionary) -> bool:
	var v = st.get("alienFollowing", null)
	return v != null and bool(v)


static func blocked(w: Dictionary, x: float, y: float, enemy := false, in_cave = null) -> bool:
	var c: bool = _in_cave(w.state) if in_cave == null else bool(in_cave)
	return w.terrain.blocked(w, x, y, enemy, c)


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
	var g = st.get("gear", null)
	var charm: bool = g is Dictionary and bool(g.get("charm", false))
	return 5 + int(_skill(st, "combat")) + (1 if charm else 0) + (3 if _skill(st, "guardian") else 0)


## model.js:83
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
	var slots = st.get("bagSlots", 20)
	if used_slots(st) > (int(slots) if slots else 20):
		st.inventory[id] = old
		return false
	return true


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


# ---------- game.js: items, save, menus ----------

## game.js:345. Into the bag, or onto the ground where (x, y) says but filed
## under Simm's scene: Simm's inCave, caveKind and house room.
static func add_or_drop(w: Dictionary, id: String, n: int, x = null, y = null) -> bool:
	var st: Dictionary = w.state
	var px: float = st.player.x if x == null else x
	var py: float = st.player.y if y == null else y
	var added := add_item(st, id, n)
	if not added:
		var room = st.interior.id if st.get("interior", null) != null else null
		var level = st.interior.get("level", 0) if st.get("interior", null) != null else 0
		st.drops.append({"id": id, "amount": n, "x": px, "y": py, "inCave": st.get("inCave", false),
			"caveKind": _cave_kind(st), "room": room, "level": level, "expires": st.worldAge + DROP_LIFETIME})
		_notify(w, MSG_BAG_FULL % str(w.names.get(id, id)))
	return added


## game.js:124. The whole state goes into one JSON string, Nups and alienWork
## included. Full precision keeps every coordinate exact.
static func save(w: Dictionary) -> void:
	var st: Dictionary = w.state
	st.wildlife = []
	st.depleted = []
	st.stumpsRemoved = []
	w.stored = JSON.stringify({"version": 6, "state": st}, "", false, true)
	_log(w, "save")


## game.js:125
static func start(w: Dictionary) -> void:
	if not w.assets_ready:
		return
	w.started = true
	_notify(w, MSG_WELCOME_BACK if w.save_found else MSG_FIRST_START)


## A page load from w.stored: game.js:31-43 (the merge, with alienFollowing
## defaulting to true at :40), :122 (a friend without a Nups record gets one
## beside Simm) and start() at :125. Module variables return to their first
## values.
static func reload_page(w: Dictionary) -> void:
	var saved = JSON.parse_string(w.stored)
	var st: Dictionary = w.state
	st.clear()
	st.merge(fresh_state(w.item_ids), true)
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
	w.build_type = null
	w.action_cooldown = 0.0
	w.autosave = 0.0
	w.pad_previous = {}
	w.menu_kind = null
	w.aim = {"x": 1.0, "y": 0.0}
	w.death = null
	w.meteor_fall = null
	w.target = null
	w.target_lock = null
	if _friend(st) and st.get("alien", null) == null:
		st.alien = {"x": st.player.x + SCENE_DX, "y": st.player.y + LOAD_DY, "inCave": st.get("inCave", false)}
	start(w)


## game.js:127, the part that pauses the game.
static func open_modal(w: Dictionary, kind: String) -> void:
	if w.death != null:
		return
	w.paused = true
	w.menu_kind = kind
	_log(w, "menu:" + kind)


## game.js:132
static func close_modal(w: Dictionary) -> void:
	w.paused = false
	w.menu_kind = null


# ---------- game.js: meteor, greeting, commands ----------

## game.js:363 candidate(): in range (strict) and, outside, on Simm's level.
static func _candidate(w: Dictionary, out: Array, kind: String, x: float, y: float, rng: float, ref = null) -> void:
	var st: Dictionary = w.state
	var p: Dictionary = st.player
	var d := hypot(p.x - x, p.y - y)
	if d < rng and (_in_cave(st) or w.terrain.height_at(x, y) == w.terrain.height_at(p.x, p.y)):
		out.append({"kind": kind, "x": x, "y": y, "d": d, "ref": ref})


## (thing.caveKind || 'forest') as game.js:364-365 read it.
static func _kind_of(thing: Dictionary) -> String:
	var k = thing.get("caveKind", null)
	return "forest" if k == null or k == "" else str(k)


## game.js:360-377 getTarget(). Inside a house it returns null: interiorTarget()
## is a stand-in here and rooms are G4-18. In a boat it returns the whale or
## stepping ashore and leaves the lock alone. Not offered because nothing in
## this slice makes them: dungeon chests (game.js:366), the rainbow (:372) and
## the prefab home (:373).
static func get_target(w: Dictionary):
	var st: Dictionary = w.state
	if st.get("interior", null) != null:
		return null
	var p: Dictionary = st.player
	if st.get("boatId", null) != null:
		if hypot(p.x - WHALE.x, p.y - WHALE.y) < WHALE_RANGE:
			return {"kind": "whale", "x": float(WHALE.x), "y": float(WHALE.y), "ref": null}
		return {"kind": "boatExit", "x": p.x, "y": p.y, "ref": null}
	var c := []
	var in_cave := _in_cave(st)
	var kind := _cave_kind(st)
	for d in st.drops:
		var room = d.get("room", null)
		if bool(d.get("inCave", false)) == in_cave and (not d.get("inCave", false) or _kind_of(d) == kind) and (room == null or room == ""):
			_candidate(w, c, "drop", d.x, d.y, 40.0, d)
	for r in w.resources:
		if bool(r.get("inCave", false)) == in_cave and (not r.get("inCave", false) or _kind_of(r) == kind) \
				and (r.get("alive", false) or (r.type == "wood" and not r.get("removed", false))):
			_candidate(w, c, "resource", r.x, r.y, 45.0, r)
	if in_cave:
		if not st.get("crystalFound", false):
			_candidate(w, c, "crystal", DUNGEON_CRYSTAL.x, DUNGEON_CRYSTAL.y, 48.0)
		_candidate(w, c, "exit", DUNGEON_SPAWN.x, DUNGEON_SPAWN.y, 48.0)
	else:
		for n in NPCS:
			_candidate(w, c, "npc", n.x, n.y, 44.0, n.id)
		for b in st.buildings:
			if ["chest", "garden", "boat", "door"].has(b.type):
				_candidate(w, c, b.type, (b.x + 0.5) * 32, (b.y + 0.5) * 32, 42.0, b)
		_candidate(w, c, "volcano", VOLCANO.x, VOLCANO.y, 60.0)
		_candidate(w, c, "campRest", BASE.x - 55, BASE.y + 6, 35.0)
		_candidate(w, c, "bench", BASE.x + 35, BASE.y, 46.0)
		_candidate(w, c, "cave", CAVE.x, CAVE.y, 58.0)
		for b in st.buildings:
			if b.type == "fire" or b.type == "furnace":
				_candidate(w, c, b.type, (b.x + 0.5) * TILE, (b.y + 0.5) * TILE, 48.0, b)
		if st.get("meteorArrived", false) and not _friend(st):
			_candidate(w, c, "alien", METEOR.x + GREET_OFFSET, METEOR.y + GREET_OFFSET, GREET_RANGE)
	return _choose(w, c)


## game.js:356, the score: lower wins.
static func _score(w: Dictionary, c: Dictionary, has_interaction: bool) -> float:
	var p: Dictionary = w.state.player
	var n: float = c.d if c.d != 0.0 else 1.0
	var dot: float = ((c.x - p.x) * w.aim.x + (c.y - p.y) * w.aim.y) / n
	var resource = c.ref if c.kind == "resource" else null
	var selected: String = TOOLS[w.tool]
	var tool_match: bool = resource != null and ((selected == "axe" and resource.type == "wood") \
			or (selected == "pickaxe" and MINE_TYPES.has(resource.type)))
	return c.d - dot * AIM_WEIGHT - (TOOL_BONUS if tool_match and not has_interaction else 0.0) \
			+ (RESOURCE_PENALTY if resource != null and has_interaction else 0.0)


## game.js:354-358 chooseTarget(): sort by score (ties keep their order, as
## V8's stable sort does), then keep the locked target while it scores at most
## LOCK_MARGIN worse than the best. Every call moves the lock.
static func _choose(w: Dictionary, cands: Array):
	if cands.is_empty():
		w.target_lock = null
		return null
	var has_interaction := false
	for c in cands:
		if c.kind != "resource" and c.kind != "drop":
			has_interaction = true
			break
	for i in cands.size():
		cands[i]["score"] = _score(w, cands[i], has_interaction)
		cands[i]["index"] = i
	cands.sort_custom(func(a, b): return a.score < b.score or (a.score == b.score and a.index < b.index))
	var best: Dictionary = cands[0]
	var held = null
	var lock = w.target_lock
	if lock != null:
		for c in cands:
			if c.kind == lock.kind and is_same(c.ref, lock.ref) and c.x == lock.x and c.y == lock.y:
				held = c
				break
	var chosen: Dictionary = held if held != null and held.score <= best.score + LOCK_MARGIN else best
	w.target_lock = chosen
	return chosen


## game.js:379-391 interact() with the branches of extraInteract() (game.js:625)
## that this slice can reach. Resting at camp only logs "rest" (sleepUntilMorning
## is GAME-005); other targets log "target:<kind>".
static func interact(w: Dictionary) -> void:
	if not w.started or w.paused or w.death != null or w.action_cooldown > 0:
		return
	if w.build_type != null:
		_log(w, "place:" + str(w.build_type))
		return
	var t = get_target(w)
	if t == null:
		_log(w, "jump")
		return
	var st: Dictionary = w.state
	match str(t.kind):
		"campRest":
			_log(w, "rest")
		"chest", "garden", "npc":
			open_modal(w, t.kind)
		"resource":
			_log(w, "collect:" + str(t.ref.type))
			w.action_cooldown = COLLECT_COOLDOWN
		"drop":
			if add_item(st, t.ref.id, t.ref.amount):
				for i in st.drops.size():
					if is_same(st.drops[i], t.ref):
						st.drops.remove_at(i)
						break
				_notify(w, MSG_PICKED_UP)
				save(w)
			else:
				_notify(w, MSG_BAG_FULL_SHORT)
		"bench", "fire", "furnace":
			open_modal(w, "craft" if t.kind == "bench" else t.kind)
		"crystal":
			st.crystalFound = true
			var got := add_or_drop(w, "crystal", 3)
			gain_xp(st, 55)
			_sound(w, "crystal")
			if got:
				_notify(w, MSG_CRYSTAL)
			save(w)
		"cave", "volcano":
			if not st.tools.has("pickaxe") or not st.tools.has("torch"):
				_notify(w, MSG_NEED_TOOLS)
				return
			enter_cave(w, t.kind == "volcano")
		"exit":
			exit_cave(w)
		"alien":
			st.alienFriend = true
			st.alienFollowing = true
			st.alien = {"x": t.x, "y": t.y, "inCave": false}
			var added := add_or_drop(w, "star", GREET_STAR)
			gain_xp(st, GREET_XP)
			_sound(w, "alien")
			if added:
				_notify(w, MSG_FRIEND)
			save(w)
		_:
			_log(w, "target:" + str(t.kind))


## game.js:394-398, the B / T command.
static func command(w: Dictionary) -> void:
	var st: Dictionary = w.state
	if not _friend(st):
		_notify(w, MSG_FIND_FIRST)
		return
	if _following(st):
		st.alienFollowing = false
		_notify(w, MSG_WAIT)
	elif bool(st.alien.get("inCave", false)) == _in_cave(st) \
			and hypot(st.alien.x - st.player.x, st.alien.y - st.player.y) < CALL_RANGE:
		st.alienFollowing = true
		_sound(w, "alien")
		_notify(w, MSG_COME)
	else:
		_notify(w, MSG_TOO_FAR)
	save(w)


## game.js:393. Only a following Nups changes scene with Simm.
static func move_scene(w: Dictionary) -> void:
	var st: Dictionary = w.state
	if _friend(st) and _following(st):
		st.alien.inCave = st.get("inCave", false)
		st.alien.x = st.player.x + SCENE_DX
		st.alien.y = st.player.y + SCENE_DY


## game.js:474. Whether an enemy at e is slowed by Nups.
static func slowed(w: Dictionary, e: Dictionary) -> bool:
	var st: Dictionary = w.state
	if not (_friend(st) and _following(st)):
		return false
	var a = st.get("alien", null)
	if a == null or bool(a.get("inCave", false)) != _in_cave(st):
		return false
	return hypot(e.x - a.x, e.y - a.y) < (FROST_SLOW_RANGE if _skill(st, "frost") else SLOW_RANGE)


## game.js:476. Follow, or work at a nest.
static func update_alien(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	if not _friend(st) or st.get("interior", null) != null:
		return
	var a: Dictionary = st.alien
	if _following(st) and bool(a.get("inCave", false)) == _in_cave(st):
		var dx: float = st.player.x - w.aim.x * FOLLOW_BEHIND - a.x
		var dy: float = st.player.y - w.aim.y * FOLLOW_BEHIND - a.y
		var n := hypot(dx, dy)
		if n > FOLLOW_STOP:
			var step := minf(n, FOLLOW_SPEED * dt)
			var nx: float = a.x + dx / n * step
			var ny: float = a.y + dy / n * step
			if not blocked(w, nx, a.y, false, a.get("inCave", false)):
				a.x = nx
			if not blocked(w, a.x, ny, false, a.get("inCave", false)):
				a.y = ny
	elif not a.get("inCave", false):
		var at_nest := false
		for b in st.buildings:
			if b.type == "nest" and hypot((b.x + 0.5) * TILE - a.x, (b.y + 0.5) * TILE - a.y) < NEST_RANGE:
				at_nest = true
				break
		if at_nest:
			st.alienWork = st.get("alienWork", 0) + dt
			if st.alienWork >= NEST_PERIOD / (1 + _skill(st, "star") * NEST_STAR_STEP):
				st.alienWork = 0
				if add_or_drop(w, "berries", HELPER_BERRIES if _skill(st, "helper") else NEST_BERRIES, a.x, a.y):
					_notify(w, MSG_NEST)


# ---------- game.js: scenes and defeat ----------

## game.js:389 (cave entry after the pickaxe and torch check)
static func enter_cave(w: Dictionary, volcano := false) -> void:
	var st: Dictionary = w.state
	st.caveDiscovered = true
	st.inCave = true
	st.caveKind = "volcano" if volcano else "forest"
	st.player.x = DUNGEON_SPAWN.x
	st.player.y = DUNGEON_SPAWN.y - 48
	move_scene(w)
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
	move_scene(w)
	save(w)


## game.js:72 enterHouse, for a house whose exit point is `outside`. Nups is
## not moved.
static func enter_house(w: Dictionary, id: String, outside: Dictionary) -> void:
	var st: Dictionary = w.state
	st.interior = {"id": id, "level": 0, "outside": outside}
	st.player.x = 6 * 32
	st.player.y = 7.5 * 32
	st.boatId = null
	st.shelterFound = true
	_notify(w, MSG_HOUSE)
	save(w)


## game.js:73. Nups is not moved.
static func leave_house(w: Dictionary) -> void:
	var st: Dictionary = w.state
	var out: Dictionary = st.interior.outside
	st.interior = null
	st.player.x = out.x
	st.player.y = out.y
	save(w)


## game.js:471
static func begin_death(w: Dictionary) -> void:
	w.death = {"time": 0.0, "restored": false}
	w.state.player.walk = 0


## game.js:472. The morning restore moves a following Nups to the camp; caveKind
## is left as it was.
static func update_death(w: Dictionary, dt: float) -> void:
	var st: Dictionary = w.state
	w.death.time = w.death.time + dt
	if w.death.time >= DEFEAT_RESTORE and not w.death.restored:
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
		move_scene(w)
		save(w)
	if w.death.time >= DEFEAT_END:
		w.death = null
		_notify(w, MSG_MORNING)


# ---------- game.js: input and the frame ----------

## game.js:525-532 for the keys Nups needs: E (greet), T (command), B (build
## menu) and Escape. Other keys belong to other GAME items and do nothing here.
static func key_down(w: Dictionary, code: String, repeat := false, modifier := false) -> void:
	if modifier or repeat:
		return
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
	if not w.started or w.death != null:
		return
	match code:
		"KeyE":
			interact(w)
		"KeyT":
			command(w)
		"KeyB":
			open_modal(w, "build")


## game.js:542-572 for the buttons Nups needs. `pad` is null (no pad) or a
## Dictionary with "buttons": the indices held down this frame. A: greet (or
## place in build mode). B: close a menu, else leave build mode, else command
## Nups. Y: build menu. View: bag. Menu: pause.
static func read_pad(w: Dictionary, pad) -> void:
	if pad == null:
		w.pad_previous = {}
		return
	var held: Array = pad.get("buttons", [])
	var pressed := func(i: int) -> bool: return held.has(i) and not w.pad_previous.get(i, false)
	if not w.assets_ready:
		_remember_pad(w, held)
		return
	if w.paused:
		if pressed.call(1) or pressed.call(9):
			close_modal(w)
	elif not w.started:
		if pressed.call(0):
			start(w)
	elif w.death == null:
		if w.build_type != null:
			if pressed.call(0) or pressed.call(7):
				interact(w)
		elif pressed.call(0):
			interact(w)
		if pressed.call(3):
			open_modal(w, "build")
		if pressed.call(8):
			open_modal(w, "bag")
		if pressed.call(9):
			open_modal(w, "pause")
		if pressed.call(1):
			if w.build_type != null:
				w.build_type = null
			else:
				command(w)
	_remember_pad(w, held)


static func _remember_pad(w: Dictionary, held: Array) -> void:
	for i in PAD_BUTTONS:
		w.pad_previous[i] = held.has(i)


## Whether this frame runs update() at all (game.js frame(): not paused, started).
static func can_update(w: Dictionary) -> bool:
	return not w.paused and w.started and w.assets_ready


## Whether Simm may move this frame: update() runs and returns early neither
## for the defeat nor for zero health (game.js:493).
static func can_move(w: Dictionary) -> bool:
	return can_update(w) and w.death == null and w.state.health > 0


## The Nups part of update() (game.js:491-523), called after Simm has moved for
## this frame. Order as in the browser: defeat, the action cooldown, time, the
## meteor, its fall, Nups, the autosave.
static func step(w: Dictionary, dt: float) -> void:
	if not can_update(w):
		return
	var st: Dictionary = w.state
	if w.death != null:
		update_death(w, dt)
		w.target = get_target(w)
		return
	if st.health <= 0:
		begin_death(w)
		w.target = get_target(w)
		return
	w.action_cooldown = maxf(0.0, w.action_cooldown - dt)
	advance_time(st, dt)
	# game.js:509
	if not st.get("meteorArrived", false) and (st.time > METEOR_TIME or st.day > 1):
		st.meteorArrived = true
		w.meteor_fall = {"time": 0.0}
		_notify(w, MSG_METEOR)
		save(w)
	# game.js:512
	if w.meteor_fall != null:
		w.meteor_fall.time = w.meteor_fall.time + dt
		if w.meteor_fall.time >= METEOR_FALL:
			_sound(w, "crystal")
			w.meteor_fall = null
	update_alien(w, dt)
	# game.js:522
	w.autosave = w.autosave + dt
	if w.autosave > AUTOSAVE:
		save(w)
		w.autosave = 0.0
	# game.js:523 updateHUD() -> :481 currentTarget=getTarget()
	w.target = get_target(w)


## Whether Nups is drawn in Simm's scene (game.js:856): a friend, Simm not in a
## house, the same inCave flag. A Nups not yet greeted stands at the meteor
## (game.js:844) once it has landed.
static func visible(w: Dictionary) -> bool:
	var st: Dictionary = w.state
	if not _friend(st):
		return st.get("meteorArrived", false) and not _in_cave(st) and st.get("interior", null) == null
	return st.get("interior", null) == null and bool(st.alien.get("inCave", false)) == _in_cave(st)
