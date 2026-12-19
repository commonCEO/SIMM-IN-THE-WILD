## Replays one scenario from production_scenarios.json with production_rules.gd
## and records frames in the same shape as fixtures/browser_production.mjs.
extends RefCounted

const Rules := preload("res://production_rules.gd")
const HOUSE_EXIT := {"x": 1032, "y": 1018}  # houseExitPoint stand-in: base + (40, 90)


static func r9(v) -> float:
	return roundf(float(v) * 1e9) / 1e9


## A number as JavaScript prints it in a join: whole numbers without ".0".
static func js_number(v) -> String:
	var f := float(v)
	if f == floorf(f) and absf(f) < 1e15:
		return str(int(f))
	return str(f)


## The recorder's setup() (browser_production.mjs) for one scenario.
static func make_world(s: Dictionary) -> Dictionary:
	var st := Rules.fresh_state()
	var w := Rules.new_world(st)
	st.player = {"x": float(s.player[0]), "y": float(s.player[1]), "face": 1, "walk": 0.0}
	for k in s.get("skills", {}):
		st.skills[k] = int(s.skills[k])
	for k in ["time", "worldAge", "hunger"]:
		if s.has(k):
			st[k] = float(s[k])
	for k in ["day", "bagSlots", "xp"]:
		if s.has(k):
			st[k] = int(s[k])
	for k in s.get("inventory", {}):
		st.inventory[k] = int(s.inventory[k])
	for b in s.get("buildings", []):
		var item := {"type": b.type, "x": int(b.x), "y": int(b.y)}
		if b.has("fuel"):
			item.fuel = float(b.fuel)
		if b.get("crop", null) != null:
			item.crop = b.crop
			item.planted = float(b.planted)
		if b.has("items"):
			var items := {}
			for k in b.items:
				items[k] = int(b.items[k])
			item.items = items
		if b.has("room"):
			item.room = b.room
			item.level = 0
			st.roomItems.append(item)
		else:
			st.buildings.append(item)
	if s.get("scene", "") == "house":
		st.interior = {"id": "test-room", "level": 0, "outside": HOUSE_EXIT.duplicate()}
	if s.has("aim"):
		w.aim = {"x": float(s.aim[0]), "y": float(s.aim[1])}
	w.started = true
	return w


## The log line the recorder writes for an input event.
static func input_line(e: Dictionary) -> String:
	var line: String = "input:" + str(e.do)
	if str(e.get("code", "")) != "":
		line += ":" + str(e.code)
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
		_:
			push_error("unknown event " + str(e.do))


## The recorder's snapshot() for the current frame.
static func snapshot(w: Dictionary, f: int, events: Array) -> Dictionary:
	var st: Dictionary = w.state
	var beds := []
	var stations := []
	for pair in [["out", st.buildings], ["room", st.roomItems]]:
		for b in pair[1]:
			var has_crop: bool = b.get("crop", null) != null
			if b.type == "garden":
				beds.append([pair[0], b.x, b.y, b.crop if has_crop else null, r9(b.planted) if has_crop else null,
					r9(Rules.crop_progress(st, b)), Rules.garden_description(st, b) if has_crop else null])
			if b.type == "fire" or b.type == "furnace":
				stations.append([pair[0], b.type, b.x, b.y, r9(b.get("fuel", 0.0)), not b.has("fuel")])
			if b.type == "chest":
				var items := {}
				for k in b.get("items", {}):
					if int(b.items[k]) != 0:
						items[k] = b.items[k]
				stations.append([pair[0], "chest", b.x, b.y, items])
	var inv := {}
	for k in Rules.ITEMS:
		inv[k] = st.inventory[k]
	return {"f": f, "p": [r9(st.player.x), r9(st.player.y)], "paused": w.paused,
		"dead": r9(w.death.time) if w.death != null else null, "hp": st.health, "day": st.day, "time": r9(st.time),
		"age": r9(st.worldAge), "nights": st.nightsSurvived, "xp": st.xp, "level": st.level, "points": st.points,
		"harvested": st.harvested, "inv": inv, "slots": Rules.used_slots(st), "beds": beds, "stations": stations,
		"room": st.get("interior", null) != null, "autosave": r9(w.autosave), "menu": Rules.menu_info(w),
		"view": Rules.view(w), "ev": events.duplicate()}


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
	return {"id": s.id, "frames": frames, "world": w}
