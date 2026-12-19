## Replays one scenario from survival_scenarios.json with survival_rules.gd and
## records frames in the same shape as fixtures/browser_survival.mjs.
extends RefCounted

const Rules := preload("res://survival_rules.gd")
const Arena := preload("res://fixtures/arena.gd")
const LOOT_IDS := ["fang", "fur", "meat", "cloth", "bone", "ironOre", "trollMoss", "stone"]
const HOUSE_EXIT := {"x": 1032, "y": 1018}  # houseExitPoint stand-in: base + (40, 90)


static func r9(v) -> float:
	return roundf(float(v) * 1e9) / 1e9


## The recorder's setup() (browser_survival.mjs) for one scenario.
static func make_world(s: Dictionary, names: Dictionary, item_ids: Array) -> Dictionary:
	var terrain := Arena.new()
	var st := Rules.fresh_state(item_ids)
	var w := Rules.new_world(st, terrain, names, item_ids)
	st.player = {"x": float(s.player[0]), "y": float(s.player[1]), "face": 1, "walk": 0}
	st.meteorArrived = true
	st.shelterFound = true
	st.caveDiscovered = true
	st.tools = s.get("tools", ["hand", "axe"]).duplicate()
	for k in s.get("skills", {}):
		st.skills[k] = s.skills[k]
	st.gear = s.get("gear", {}).duplicate()
	st.health = s.health if s.has("health") else Rules.max_health(st)
	if s.has("time"):
		st.time = s.time
	if s.has("worldAge"):
		st.worldAge = s.worldAge
	if s.has("day"):
		st.day = s.day
	if s.has("bagSlots"):
		st.bagSlots = s.bagSlots
	if s.has("effects"):
		st.effects = s.effects.duplicate()
	for k in s.get("inventory", {}):
		st.inventory[k] = int(s.inventory[k])
	if s.has("xp"):
		st.xp = s.xp
	if s.has("alien"):
		st.alienFriend = true
		st.alienFollowing = s.alien.following
		st.alien = {"x": float(s.alien.x), "y": float(s.alien.y), "inCave": s.get("scene", "") in ["cave", "volcano"]}
	for f in s.get("fires", []):
		st.buildings.append({"type": "fire", "x": f.x, "y": f.y, "fuel": f.fuel})
	for k in ["hunger", "thirst", "heat", "starve", "heatDamage", "nightsSurvived"]:
		if s.has(k):
			st[k] = s[k]
	if s.has("order"):
		st.home.order = {"level": s.order.level, "readyDay": s.order.readyDay}
	if s.get("scene", "") == "cave":
		st.inCave = true
		st.caveKind = "forest"
	if s.get("scene", "") == "volcano":
		st.inCave = true
		st.caveKind = "volcano"
	if s.get("scene", "") == "house":
		st.interior = {"id": "test-room", "level": 0, "outside": HOUSE_EXIT.duplicate()}
	for a in s.get("animals", []):
		var hp = a.get("hp", Rules.creature_health(a.type))
		var e: Dictionary
		if Rules.HOSTILE_TYPES.has(a.type):
			e = {"type": a.type, "x": float(a.x), "y": float(a.y), "homeX": float(a.get("homeX", a.x)), "homeY": float(a.get("homeY", a.y)),
				"hp": hp, "dir": 0, "timer": 1, "step": 0}
		else:
			e = {"type": a.type, "x": float(a.x), "y": float(a.y), "homeX": float(a.x), "homeY": float(a.y), "dir": a.get("dir", 0),
				"timer": a.get("timer", 1), "step": 0, "hp": a.get("hp", 3 if a.type == "deer" else 1)}
		if a.get("chasing", false):
			e.chasing = true
		w.animals.append(e)
	for z in s.get("zombies", []):
		w.zombies.append({"x": float(z.x), "y": float(z.y), "hp": z.get("hp", 2), "hit": 0})
	w.seed = int(s.get("batSeed", 1742))
	Rules.build_bats(w)
	w.seed = int(s.get("seed", 1742))
	for pair in s.get("batHp", []):
		w.bats[int(pair[0])].hp = pair[1]
	for t in s.get("batPos", []):
		w.bats[int(t[0])].x = float(t[1])
		w.bats[int(t[0])].y = float(t[2])
	if s.has("invulnerable"):
		w.invulnerable = float(s.invulnerable)
	if s.has("aim"):
		w.aim = {"x": float(s.aim[0]), "y": float(s.aim[1])}
	w.tool = Rules.TOOLS.find(s.get("tool", "hand"))
	terrain.sheltered = bool(s.get("sheltered", false))
	w.started = true
	return w


static func apply_event(w: Dictionary, e: Dictionary, pad_box: Array) -> void:
	var code: String = e.get("code", "")
	w.log.append("input:" + e.do + (":" + code if code != "" else ""))
	match e.do:
		"keydown":
			Rules.key_down(w, code, bool(e.get("repeat", false)))
		"keyup":
			Rules.key_up(w, code)
		"pad":
			var buttons := []
			for b in e.get("buttons", []):
				buttons.append(int(b))
			pad_box[0] = {"buttons": buttons, "axes": e.get("axes", [0, 0, 0, 0])}
		"nopad":
			pad_box[0] = null
		"blur":
			Rules.blur(w)
		"menu":
			Rules.open_modal(w, e.get("kind", "pause"))
		"close":
			Rules.close_modal(w)
		"enter_cave":
			Rules.enter_cave(w, e.get("kind", "cave") == "volcano")
		"rest":
			Rules.sleep_until_morning(w)
		"use":
			Rules.use_bag_item(w, e.id)
		"exit_cave":
			Rules.exit_cave(w)
		"enter_house":
			Rules.enter_house(w, "test-room", HOUSE_EXIT.duplicate())
		"leave_house":
			Rules.leave_house(w)
		"reload":
			Rules.reload_page(w)
		"save":
			Rules.save(w)
		"tool":
			Rules.select_tool(w, Rules.TOOLS.find(e.id))
		"sheltered":
			w.terrain.sheltered = bool(e.value)
		_:
			push_error("unknown event " + str(e.do))


## The recorder's snapshot() for the current frame.
static func snapshot(w: Dictionary, f: int, events: Array) -> Dictionary:
	var st: Dictionary = w.state
	var ent := []
	if st.get("interior", null) != null:
		pass
	elif st.get("inCave", false):
		var kind: String = "forest" if st.get("caveKind", null) == null else str(st.caveKind)
		for i in w.bats.size():
			var b: Dictionary = w.bats[i]
			var bk: String = "forest" if b.get("caveKind", null) == null else str(b.caveKind)
			if bk == kind:
				ent.append(["bat", i, r9(b.x), r9(b.y), b.hp, bool(b.get("slowed", false))])
	else:
		for z in w.zombies:
			ent.append(["zombie", 0, r9(z.x), r9(z.y), z.hp, bool(z.get("slowed", false))])
		for a in w.animals:
			var calm = a.get("calmUntil", null)
			ent.append([a.type, 0, r9(a.x), r9(a.y), a.hp, bool(a.get("slowed", false)), bool(a.get("chasing", false)),
				r9(0 if calm == null else calm)])
	var arrows := []
	for a in w.arrows:
		arrows.append([r9(a.x), r9(a.y), r9(a.remaining), r9(a.damage), bool(a.inCave)])
	var drops := []
	for d in st.drops:
		drops.append([d.id, d.amount, r9(d.x), r9(d.y), bool(d.get("inCave", false))])
	var loot := {}
	for k in LOOT_IDS:
		loot[k] = st.inventory[k]
	var returns := []
	for r in st.wildlifeReturns:
		returns.append([r.animal.type, r9(r.at)])
	var alien = null
	if st.get("alien", null) != null:
		alien = [r9(st.alien.x), r9(st.alien.y), bool(st.alien.get("inCave", false))]
	var food := {}
	for k in ["stew", "cookedFish", "roast", "bakedPotato", "carrot", "banana", "berries", "water"]:
		food[k] = st.inventory[k]
	var home := Rules.home_state(st)
	var bat_hp := []
	for b in w.bats:
		bat_hp.append(b.hp)
	return {"f": f, "p": [r9(st.player.x), r9(st.player.y)], "hp": st.health, "inv": r9(w.invulnerable), "cd": r9(w.action_cooldown),
		"ch": r9(w.charge.time) if w.charge != null else null, "aim": [r9(w.aim.x), r9(w.aim.y)],
		"dead": r9(w.death.time) if w.death != null else null, "paused": w.paused, "tool": Rules.TOOLS[int(w.tool)],
		"arrows": arrows, "ent": ent, "drops": drops, "xp": st.xp, "level": st.level, "points": st.points, "loot": loot,
		"day": st.day, "time": r9(st.time), "age": r9(st.worldAge), "inCave": bool(st.get("inCave", false)),
		"room": st.get("interior", null) != null, "returns": returns, "alien": alien,
		"hunger": r9(st.hunger), "thirst": r9(st.thirst), "heat": r9(st.heat), "starve": r9(st.get("starve", 0)),
		"heatDamage": r9(st.get("heatDamage", 0)), "nights": st.nightsSurvived,
		"home": [home.level, home.order.readyDay if home.get("order", null) != null else null], "food": food,
		"caveKind": st.get("caveKind", null), "menu": w.menu_kind, "bag": w.bag_feedback, "bats": bat_hp,
		"ev": events.duplicate()}


## Runs a whole scenario; returns {id, frames} like the recorder.
static func run(s: Dictionary, names: Dictionary, item_ids: Array) -> Dictionary:
	var w := make_world(s.setup, names, item_ids)
	var fps: float = s.get("fps", 60)
	var dt := 1.0 / fps
	var every: int = int(s.get("every", 6))
	var frames := []
	var pad_box := [null]
	var by_frame := {}
	for e in s.get("events", []):
		var f := int(e.f)
		if not by_frame.has(f):
			by_frame[f] = []
		by_frame[f].append(e)
	for f in int(s.frames):
		w.log.clear()
		var now_ms := f * dt * 1000.0
		for e in by_frame.get(f, []):
			apply_event(w, e, pad_box)
		Rules.frame(w, dt, pad_box[0], now_ms)
		var events: Array = w.log.duplicate()
		var notable := false
		for e in events:
			if not str(e).begins_with("input"):
				notable = true
		if f % every == 0 or f == int(s.frames) - 1 or notable:
			frames.append(snapshot(w, f, events))
	return {"id": s.id, "frames": frames, "world": w}
