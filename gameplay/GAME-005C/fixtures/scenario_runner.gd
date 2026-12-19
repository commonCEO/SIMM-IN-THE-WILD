## Replays one scenario from house_scenarios.json with house_rules.gd and
## records frames in the same shape as fixtures/browser_house.mjs.
extends RefCounted

const Rules := preload("res://house_rules.gd")

## The recorder's stand-in terrain and its yard tree (browser_house.mjs ARENA).
const TERRAIN := {
	"sea_x": 164 * 32,
	"pond": {"x0": 1504, "y0": 1088, "x1": 1696, "y1": 1280},
	"oasis": {"x": 110 * 32, "y": 65 * 32, "r": 56},
	"cave_room": {"x0": 64, "y0": 64, "x1": 2240, "y1": 1600},
	"pillar": {"x0": 1152, "y0": 768, "x1": 1216, "y1": 832},
}
const YARD_TREE := {"id": 900, "x": 820, "y": 1160, "type": "wood"}
## Fields written as "=" when they equal the previous recorded frame.
const COMPACT := ["inv", "tools", "gear", "home", "buildings", "roomItems", "interior", "res", "menu", "view"]


static func r9(v) -> float:
	return roundf(float(v) * 1e9) / 1e9


## A number as JavaScript prints it in a join: whole numbers without ".0".
static func js_number(v) -> String:
	var f := float(v)
	if f == floorf(f) and absf(f) < 1e15:
		return str(int(f))
	return str(f)


## Deep equality with numbers compared by value, as JSON.stringify sees them.
static func same(a, b) -> bool:
	if (a is float or a is int) and (b is float or b is int):
		return float(a) == float(b)
	if a is Array and b is Array:
		if a.size() != b.size():
			return false
		for i in a.size():
			if not same(a[i], b[i]):
				return false
		return true
	if a is Dictionary and b is Dictionary:
		if a.size() != b.size():
			return false
		for k in a:
			if not b.has(k) or not same(a[k], b[k]):
				return false
		return true
	return typeof(a) == typeof(b) and a == b


static func new_world() -> Dictionary:
	return Rules.new_world(Rules.fresh_state(), TERRAIN, [YARD_TREE])


## The recorder's setup() (browser_house.mjs) for one scenario or probe.
static func make_world(s: Dictionary) -> Dictionary:
	var w := new_world()
	var st: Dictionary = w.state
	st.player = {"x": float(s.player[0]), "y": float(s.player[1]), "face": 1, "walk": 0.0}
	st.meteorArrived = true
	st.shelterFound = true
	st.caveDiscovered = true
	if s.has("tools"):
		st.tools = s.tools.duplicate()
	for k in s.get("skills", {}):
		st.skills[k] = int(s.skills[k])
	for k in ["time", "worldAge", "hunger"]:
		if s.has(k):
			st[k] = float(s[k])
	for k in ["day", "bagSlots", "xp", "health"]:
		if s.has(k):
			st[k] = int(s[k])
	if s.has("gear"):
		st.gear = s.gear.duplicate()
	if s.has("home"):
		var order = null
		if s.home.get("order", null) != null:
			order = {"level": int(s.home.order.level), "readyDay": int(s.home.order.readyDay)}
		st.home = {"level": int(s.home.level), "x": 24, "y": 33, "order": order}
	for k in s.get("inventory", {}):
		st.inventory[k] = int(s.inventory[k])
	for b in s.get("buildings", []):
		var item := {"type": b.type, "x": int(b.x), "y": int(b.y)}
		if b.has("fuel"):
			item.fuel = float(b.fuel)
		if b.has("items"):
			var items := {}
			for k in b.items:
				items[k] = int(b.items[k])
			item.items = items
		if b.has("room"):
			item.room = b.room
			item.level = int(b.get("level", 0))
			st.roomItems.append(item)
		else:
			st.buildings.append(item)
	if s.has("interior"):
		st.interior = {"id": s.interior.id, "level": int(s.interior.get("level", 0)),
			"outside": Rules.house_exit_point(Rules.prefab_house(st))}
	if s.get("inCave", false):
		st.inCave = true
	Rules.build_resources(w)
	Rules.clear_npc_space(w)
	Rules.clear_home_space(w)
	if s.has("aim"):
		w.aim = {"x": float(s.aim[0]), "y": float(s.aim[1])}
	w.started = true
	return w


## The log line the recorder writes for an input event.
static func input_line(e: Dictionary) -> String:
	var line: String = "input:" + str(e.do)
	if str(e.get("code", "")) != "":
		line += ":" + str(e.code)
	if str(e.get("kind", "")) != "":
		line += ":" + str(e.kind)
	if e.has("buttons"):
		var parts := []
		for b in e.buttons:
			parts.append(js_number(b))
		line += ":" + "+".join(parts)
	if e.has("axes"):
		var parts := []
		for a in e.axes:
			parts.append(js_number(a))
		line += ":" + "/".join(parts)
	return line


static func apply_event(w: Dictionary, e: Dictionary, pad_box: Array) -> void:
	w.log.append(input_line(e))
	match e.do:
		"keydown":
			Rules.key_down(w, str(e.code), bool(e.get("repeat", false)))
		"keyup":
			Rules.key_up(w, str(e.code))
		"pad":
			var buttons := []
			for b in e.get("buttons", []):
				buttons.append(int(b))
			var axes := []
			for a in e.get("axes", [0, 0, 0, 0]):
				axes.append(float(a))
			pad_box[0] = {"buttons": buttons, "axes": axes}
		"nopad":
			pad_box[0] = null
		"blur":
			Rules.blur(w)
		"reload":
			Rules.reload_page(w)
		"hurt":
			w.state.health = 0
		"open":
			Rules.open_menu(w, str(e.kind))
		_:
			push_error("unknown event " + str(e.do))


static func building(b: Dictionary) -> Array:
	var extra := {}
	if b.has("room"):
		extra.room = b.room
		extra.level = b.get("level", null)
	if b.has("fuel"):
		extra.fuel = r9(b.fuel)
	if b.has("items"):
		var items := {}
		for k in b.items:
			if int(b.items[k]) != 0:
				items[k] = b.items[k]
		extra.items = items
	if b.has("paidWood"):
		extra.paidWood = b.paidWood
	if b.has("rotation"):
		extra.rotation = b.rotation
	if b.has("open"):
		extra.open = b.open
	return [b.type, b.x, b.y, extra]


## The recorder's snapshot() for the current frame.
static func snapshot(w: Dictionary, f: int, events: Array) -> Dictionary:
	var st: Dictionary = w.state
	var home := Rules.home_state(st)
	var inv := {}
	for k in Rules.NAMES:
		inv[k] = st.inventory[k]
	var buildings := []
	for b in st.buildings:
		buildings.append(building(b))
	var room_items := []
	for b in st.roomItems:
		room_items.append(building(b))
	var interior = null
	if st.get("interior", null) != null:
		interior = {"id": st.interior.id, "level": st.interior.level,
			"outside": [r9(st.interior.outside.x), r9(st.interior.outside.y)]}
	var res := []
	for r in w.resources:
		var key := str(r.id)
		res.append([r.id, r.alive, r.removed, r9(st.regrowth[key]) if st.regrowth.has(key) else null])
	var order = null
	if home.order != null:
		order = {"level": home.order.level, "readyDay": home.order.readyDay}
	return {"f": f, "p": [r9(st.player.x), r9(st.player.y)], "paused": w.paused,
		"dead": r9(w.death.time) if w.death != null else null, "hp": st.health, "maxhp": Rules.max_health(st),
		"day": st.day, "time": r9(st.time), "age": r9(st.worldAge), "nights": st.nightsSurvived, "xp": st.xp,
		"level": st.level, "points": st.points, "inv": inv, "slots": Rules.used_slots(st), "bag": st.bagSlots,
		"tools": st.tools.duplicate(), "gear": st.get("gear", {}).duplicate(),
		"home": {"level": home.level, "order": order}, "buildings": buildings, "roomItems": room_items,
		"interior": interior, "build": w.build_type, "rotation": w.rotation,
		"cursor": [w.build_cursor.x, w.build_cursor.y] if w.build_cursor != null else null, "input": w.input_mode,
		"res": res, "beacon": bool(st.get("beaconBuilt", false)), "autosave": r9(w.autosave),
		"menu": Rules.menu_info(w), "view": Rules.view(w), "ev": events.duplicate()}


static func compact(frames: Array) -> Array:
	var prev := {}
	for fr in frames:
		for k in COMPACT:
			if prev.has(k) and same(prev[k], fr[k]):
				fr[k] = "="
			else:
				prev[k] = fr[k]
	return frames


## Runs a whole scenario; returns {id, frames, world} like the recorder.
static func run(s: Dictionary) -> Dictionary:
	var w := make_world(s.setup)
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
		if f % every == 0 or f == int(s.frames) - 1 or not events.is_empty():
			frames.append(snapshot(w, f, events))
	return {"id": s.id, "frames": compact(frames), "world": w}


## The recorder's runProbe(): placement() asked for each type and tile.
static func probe(pr: Dictionary) -> Dictionary:
	var w := make_world(pr.setup)
	var out := []
	for type in pr.types:
		w.build_type = type
		w.rotation = "auto"
		for t in pr.tiles:
			var gx := int(t[0])
			var gy := int(t[1])
			out.append([type, gx, gy, Rules.placement(w, (gx + 0.5) * 32, (gy + 0.5) * 32).reason])
	return {"id": pr.id, "answers": out}
