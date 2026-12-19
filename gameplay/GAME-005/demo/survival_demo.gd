extends Node2D
## DEMO ONLY. A placeholder survival and recovery demo driven by survival_rules.gd, not
## production art. Keyboard and controller input are turned into the browser's key codes and
## its standard pad layout, then survival_rules.gd runs the browser 0.6 frame (game.js:491-525,
## :526-579). Coloured tiles and circles stand in for the map, lava, Simm, Nups and creatures.
## Biomes and lava lines are the real 0.6 functions on the real map coordinates. The save
## lives in memory only.
##
## Browser 0.6 input: WASD or arrows move, E acts (here only the camp rest spot), R eats,
## Space swings, 1 to 6 pick a tool, Esc pauses, I / C / K / J open the bag. Pad: left stick
## moves, A acts, LT eats, X swings, LB and RB change tools, View the bag, Menu pause, B closes.
## Demo only: F1 to F4 and F6 to F8 presets, F5 save to memory, F9 load from memory, F10 enter
## or leave the volcano cave, F11 refill food and water, F12 drink (the bag's Use on water),
## Tab shelter flag.

const Rules := preload("res://survival_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoText := preload("res://demo/demo_text.gd")

## Godot physical keys to the browser's KeyboardEvent.code values read by game.js:525-534.
const KEY_CODES := {
	KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_ENTER: "Enter",
	KEY_1: "Digit1", KEY_2: "Digit2", KEY_3: "Digit3", KEY_4: "Digit4", KEY_5: "Digit5", KEY_6: "Digit6",
	KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD",
	KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight",
	KEY_E: "KeyE", KEY_R: "KeyR", KEY_C: "KeyC", KEY_K: "KeyK", KEY_I: "KeyI", KEY_J: "KeyJ",
	KEY_B: "KeyB", KEY_T: "KeyT", KEY_F: "KeyF",
}
## Godot joypad buttons to the standard Gamepad API indices game.js reads.
const PAD_BUTTONS := {
	JOY_BUTTON_A: 0, JOY_BUTTON_B: 1, JOY_BUTTON_X: 2, JOY_BUTTON_Y: 3,
	JOY_BUTTON_LEFT_SHOULDER: 4, JOY_BUTTON_RIGHT_SHOULDER: 5, JOY_BUTTON_BACK: 8, JOY_BUTTON_START: 9,
	JOY_BUTTON_LEFT_STICK: 10, JOY_BUTTON_RIGHT_STICK: 11,
	JOY_BUTTON_DPAD_UP: 12, JOY_BUTTON_DPAD_DOWN: 13, JOY_BUTTON_DPAD_LEFT: 14, JOY_BUTTON_DPAD_RIGHT: 15,
}
## The triggers are axes in Godot and buttons 6 and 7 in the browser, down past 0.25 (game.js:547).
const TRIGGER_BUTTONS := {JOY_AXIS_TRIGGER_LEFT: 6, JOY_AXIS_TRIGGER_RIGHT: 7}
const STICK_AXES := {JOY_AXIS_LEFT_X: 0, JOY_AXIS_LEFT_Y: 1, JOY_AXIS_RIGHT_X: 2, JOY_AXIS_RIGHT_Y: 3}
const TRIGGER_DOWN := 0.25
const PRESET_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F6, KEY_F7, KEY_F8]
const DEMO_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5, KEY_F6, KEY_F7, KEY_F8, KEY_F9, KEY_F10, KEY_F11, KEY_F12, KEY_TAB]
const POOLS := [[11, 25], [13, 44], [41, 42], [51, 9]]

const PRESET_SETUPS := [
	{"player": [970, 934], "time": 290, "worldAge": 290, "hunger": 30, "thirst": 60, "health": 3,
		"order": {"level": 1, "readyDay": 2}, "inventory": {"berries": 3, "stew": 1, "water": 2}},
	{"player": [3520, 1600], "time": 10, "worldAge": 10, "thirst": 10, "inventory": {"water": 1}},
	{"player": [3584, 2080], "time": 10, "worldAge": 10, "thirst": 20},
	{"player": [4424, 3524], "time": 10, "worldAge": 10},
	{"player": [4334, 3584], "time": 10, "worldAge": 214},
	{"scene": "volcano", "player": [1372, 1344], "time": 10, "worldAge": 10, "health": 2,
		"alien": {"x": 1200, "y": 1300, "following": false}},
	{"player": [992, 960], "time": 10, "worldAge": 10, "health": 1, "invulnerable": 2.0, "hunger": 0, "starve": 13.5},
]

const BIOME_COLOR := {
	"forest": Color("4f7a3a"), "desert": Color("c9a95c"), "volcano": Color("4a3a36"), "snow": Color("dfe7ea"),
	"jungle": Color("2f6b3f"), "sea": Color("2d5f8c"),
}
const COLOR_LAVA := Color("ff7a2a")
const COLOR_CAVE := Color("2a2530")
const COLOR_CAVE_FLOOR := Color("3d3546")
const COLOR_ROOM := Color("8a6a48")
const COLOR_WATER := Color("3b78a8")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_WARN := Color("f0a868")

var w: Dictionary
var preset := 0
var auto_frames := true
var last_events: Array = []
var log_lines: Array = []
var toast := ""
var toast_left := 0.0
var _now_ms := 0.0
var _pad_on := false
var _pad_buttons := {}
var _pad_axes := [0.0, 0.0, 0.0, 0.0]
var _ids := {}


func _ready() -> void:
	load_preset(0)
	if Input.get_connected_joypads().size() > 0:
		_pad_on = true
	Input.joy_connection_changed.connect(_on_joy_connection)


func _process(delta: float) -> void:
	if auto_frames:
		tick(minf(delta, 0.05))


## One browser frame (game.js:882): read the pad, then update. What input handling logged
## since the last frame counts with this frame, as the recorders count it. Tests call this.
func tick(dt: float) -> void:
	_now_ms += dt * 1000.0
	Rules.frame(w, dt, pad_state(), _now_ms)
	last_events = w.log.duplicate()
	w.log.clear()
	for e in last_events:
		_note(str(e))
	toast_left = maxf(0.0, toast_left - dt)
	queue_redraw()


## The pad as game.js reads it: null with no pad, else pressed standard indices and four axes.
func pad_state():
	if not _pad_on:
		return null
	var pressed := []
	for b in _pad_buttons:
		if _pad_buttons[b]:
			pressed.append(b)
	pressed.sort()
	return {"buttons": pressed, "axes": _pad_axes.duplicate()}


func load_preset(i: int) -> void:
	preset = i
	load_setup(PRESET_SETUPS[i])
	log_lines.clear()
	_note("demo: preset %s %s" % [preset_key_name(i), DemoText.PRESETS[i][0]])


static func preset_key_name(i: int) -> String:
	return "F%d" % (i + 1 if i < 4 else i + 2)


## A world from a scenario-style setup (fixtures/scenario_runner.gd).
func load_setup(setup: Dictionary) -> void:
	if _ids.is_empty():
		_ids = _item_ids()
	w = Runner.make_world(setup, _ids.names, _ids.ids)
	last_events = []
	toast = ""
	toast_left = 0.0
	queue_redraw()


func _item_ids() -> Dictionary:
	var f := FileAccess.open("res://fixtures/browser_survival.json", FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text()) if f != null else null
	if d is Dictionary:
		return {"names": d.names, "ids": d.item_ids}
	return {"names": {}, "ids": []}


func _on_joy_connection(_device: int, connected: bool) -> void:
	joy_connection(connected)


## A pad appears or goes away. With no pad game.js forgets the previous buttons (game.js:545).
func joy_connection(connected: bool) -> void:
	_pad_on = connected
	if not connected:
		_pad_buttons.clear()
		_pad_axes = [0.0, 0.0, 0.0, 0.0]


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and not w.is_empty():
		# game.js:535, window blur.
		Rules.blur(w)


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventKey:
		var code: int = ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode
		if DEMO_KEYS.has(code):
			if ev.pressed and not ev.echo:
				_demo_key(code)
			return true
		if not KEY_CODES.has(code):
			return false
		if ev.pressed:
			Rules.key_down(w, KEY_CODES[code], ev.echo)
		else:
			Rules.key_up(w, KEY_CODES[code])
		return true
	if ev is InputEventJoypadButton:
		_pad_on = true
		if PAD_BUTTONS.has(ev.button_index):
			_pad_buttons[PAD_BUTTONS[ev.button_index]] = ev.pressed
			return true
		return false
	if ev is InputEventJoypadMotion:
		_pad_on = true
		if TRIGGER_BUTTONS.has(ev.axis):
			_pad_buttons[TRIGGER_BUTTONS[ev.axis]] = ev.axis_value > TRIGGER_DOWN
			return true
		if STICK_AXES.has(ev.axis):
			_pad_axes[STICK_AXES[ev.axis]] = ev.axis_value
			return true
		return false
	return false


func _demo_key(code: int) -> void:
	if PRESET_KEYS.has(code):
		load_preset(PRESET_KEYS.find(code))
	elif code == KEY_F5:
		Rules.save(w)
		_note("demo: saved to memory")
	elif code == KEY_F9:
		if w.stored == null:
			_note("demo: nothing saved yet")
		else:
			Rules.reload_page(w)
			_note("demo: loaded from memory")
	elif code == KEY_F10:
		if w.death != null:
			_note("demo: not during the defeat")
		elif w.state.get("inCave", false):
			Rules.exit_cave(w)
			_note("demo: left the cave")
		else:
			Rules.enter_cave(w, true)
			_note("demo: entered the volcano cave")
	elif code == KEY_F11:
		for k in ["berries", "stew", "water"]:
			w.state.inventory[k] = int(w.state.inventory[k]) + 2
		_note("demo: +2 berries, stew and water")
	elif code == KEY_F12:
		var line: String = Rules.use_bag_item(w, "water")
		_note("demo: bag Use on water: " + line)
	elif code == KEY_TAB:
		w.terrain.sheltered = not w.terrain.sheltered
		_note("demo: shelter %s" % ("on" if w.terrain.sheltered else "off"))
	# What the key logged (save, the welcome toast, the bag Use) counts with the next
	# frame, as the recorders count an event that arrives before a frame.
	queue_redraw()


func _note(line: String) -> void:
	if line.begins_with("notify:"):
		toast = line.substr(7)
		toast_left = 3.0
	if line == "save" and log_lines.size() > 0 and log_lines[-1] == "save":
		return
	log_lines.append(line)
	while log_lines.size() > 9:
		log_lines.pop_front()


## English for a browser toast, for the demo panel only.
static func toast_english(text: String) -> String:
	if DemoText.TOAST_EN.has(text):
		return DemoText.TOAST_EN[text]
	if text.ends_with(" k\u00f5htu"):
		return text.replace(" k\u00f5htu", " hunger")
	return ""


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	var st: Dictionary = w.state
	var size_px := get_viewport_rect().size
	var off: Vector2 = size_px / 2.0 - Vector2(st.player.x, st.player.y)
	var font := ThemeDB.fallback_font
	var room = st.get("interior", null)
	if room != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color("1c1712"))
		draw_rect(Rect2(Vector2(64, 64) + off, Vector2(256, 192)), COLOR_ROOM)
	elif st.get("inCave", false):
		draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_CAVE)
		draw_rect(Rect2(Vector2(64, 64) + off, Vector2(2176, 1536)), COLOR_CAVE_FLOOR)
		draw_rect(Rect2(Vector2(1152, 768) + off, Vector2(64, 64)), COLOR_CAVE)
		if st.get("caveKind", null) == "volcano":
			for t in POOLS:
				var c := Vector2(t[0] * 32, t[1] * 32) + off
				draw_circle(c, 24, Color(1, 0.48, 0.16, 0.35))
				draw_circle(c, 14, COLOR_LAVA)
		for b in w.bats:
			if b.hp > 0 and Rules._entity_cave_kind(b) == Rules._cave_kind(st):
				draw_circle(Vector2(b.x, b.y) + off, 6.0 + 2.0 * b.hp, Color("8f6bb3"))
	else:
		_draw_map(off, size_px)
	for d in st.drops:
		if bool(d.get("inCave", false)) == bool(st.get("inCave", false)) and room == null:
			draw_rect(Rect2(Vector2(d.x - 4, d.y - 4) + off, Vector2(8, 8)), Color("e8d36a"))
	if room == null and not st.get("inCave", false):
		for z in w.zombies:
			draw_circle(Vector2(z.x, z.y) + off, 12, Color("7d9a6a"))
	var alien = st.get("alien", null)
	if alien != null and st.get("alienFriend", false) and room == null and bool(alien.get("inCave", false)) == bool(st.get("inCave", false)):
		draw_circle(Vector2(alien.x, alien.y) + off, 9, Color("8fe3ef"))
		draw_string(font, Vector2(alien.x - 18, alien.y - 14) + off, "Nups %s" % ("follows" if st.alienFollowing else "waits"), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	for a in w.arrows:
		var head := Vector2(a.x, a.y) + off
		var dir := Vector2(a.vx, a.vy).normalized()
		draw_line(head - dir * 14, head, Color("f6e7c1"), 2.0)
	_draw_simm(off)
	_draw_hud(size_px, font)


## Outdoors: the real biome map on a 32 px grid round Simm, lava lines on a 16 px grid in
## the volcano, the crater's 140 px eruption ring, the pond, the oasis and the camp rest spot.
func _draw_map(off: Vector2, size_px: Vector2) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(Vector2.ZERO, size_px), BIOME_COLOR.forest)
	var x0 := floorf((st.player.x - size_px.x / 2) / 32) * 32
	var y0 := floorf((st.player.y - size_px.y / 2) / 32) * 32
	var any_volcano := false
	for gy in int(size_px.y / 32) + 2:
		for gx in int(size_px.x / 32) + 2:
			var x := x0 + gx * 32
			var y := y0 + gy * 32
			var b := Rules.biome_at(x + 16, y + 16)
			if b == "volcano":
				any_volcano = true
			if b != "forest":
				draw_rect(Rect2(Vector2(x, y) + off, Vector2(32, 32)), BIOME_COLOR.get(b, Color.MAGENTA))
	if any_volcano:
		for gy in int(size_px.y / 16) + 3:
			for gx in int(size_px.x / 16) + 3:
				var x := x0 + gx * 16
				var y := y0 + gy * 16
				if Rules.lava_at(x + 8, y + 8):
					draw_rect(Rect2(Vector2(x, y) + off, Vector2(16, 16)), COLOR_LAVA)
		var phase := Rules.eruption_phase(st.worldAge)
		var crater := Vector2(Rules.VOLCANO.x, Rules.VOLCANO.y) + off
		var ring := Color("e05a4a") if phase == "erupting" else (COLOR_WARN if phase == "warning" else Color(1, 1, 1, 0.25))
		draw_arc(crater, 140, 0, TAU, 64, ring, 3.0)
		draw_circle(crater, 30, Color("2b201d"))
	draw_rect(Rect2(Vector2(1504, 1088) + off, Vector2(192, 192)), COLOR_WATER)
	draw_circle(Vector2(Rules.LAKE.x, Rules.LAKE.y) + off, 56, COLOR_WATER)
	draw_arc(Vector2(Rules.LAKE.x, Rules.LAKE.y) + off, 70, 0, TAU, 48, Color(0.6, 0.85, 1, 0.5), 1.0)
	var rest := Rules.CAMP_REST + off
	draw_arc(rest, Rules.CAMP_REST_REACH, 0, TAU, 32, Color("f1d793"), 2.0)
	draw_string(ThemeDB.fallback_font, rest + Vector2(-30, -40), "rest (E / A)", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	var home := Rules.home_state(st)
	if int(home.level) > 0:
		draw_rect(Rect2(Vector2((home.x - 2) * 32, (home.y - 3) * 32) + off, Vector2(160, 112)), Color("9c7a52"))


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	var body := Color("f3c98b")
	if w.invulnerable > 0 and int(w.elapsed * 10) % 2 == 0:
		body = Color("fff3dd")
	draw_circle(c, 11, body)
	draw_line(c, c + Vector2(w.aim.x, w.aim.y) * 30, Color("ffffff"), 2.0)


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(0, 0, size_px.x, 78), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-005 SURVIVAL AND RECOVERY (BROWSER 0.6 RULES) · DEMO · %s %s" % [preset_key_name(preset), DemoText.PRESETS[preset][0]], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, COLOR_TEXT)
	var hearts := ""
	for i in Rules.max_health(st):
		hearts += "#" if i < st.health else "-"
	var here := "volcano cave" if st.get("caveKind", null) == "volcano" and st.get("inCave", false) else ("forest cave" if st.get("inCave", false) else ("house" if st.get("interior", null) != null else Rules.biome_at(st.player.x, st.player.y)))
	draw_string(font, Vector2(12, 42), "Hearts %s %d / %d · protection %.2f s · hunger %.2f · thirst %.2f · heat %.1f · starving timer %.2f · heat timer %.2f" % [
		hearts, st.health, Rules.max_health(st), w.invulnerable, st.hunger, st.thirst, st.heat, st.get("starve", 0), st.get("heatDamage", 0)],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
	var home := Rules.home_state(st)
	var order := "none" if home.get("order", null) == null else "ready on day %d" % int(home.order.readyDay)
	draw_string(font, Vector2(12, 62), "Day %d · time %.1f s (%s) · world age %.1f (%s) · nights %d · XP %d · house level %d, order %s · here: %s%s" % [
		st.day, st.time, "night" if st.time >= 300 else "daytime", st.worldAge, Rules.eruption_phase(st.worldAge), st.get("nightsSurvived", 0),
		st.xp, int(home.level), order, here, " · ON LAVA" if Rules.is_outside(w) and Rules.lava_at(st.player.x, st.player.y) else ""],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
	var bag := []
	for k in Rules.EAT_ORDER + ["water"]:
		if st.inventory.get(k, 0) > 0:
			bag.append("%s %d" % [k, st.inventory[k]])
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s" % str(pad.buttons)
	draw_rect(Rect2(0, size_px.y - 110, size_px.x, 110), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, size_px.y - 92), "Bag: %s · %s" % [", ".join(bag) if bag.size() > 0 else "no food or water", pad_text],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
	if log_lines.size() > 0:
		draw_rect(Rect2(size_px.x - 304, 146, 296, 12 + log_lines.size() * 17), Color(0, 0, 0, 0.55))
	for i in log_lines.size():
		draw_string(font, Vector2(size_px.x - 296, 164 + i * 17), str(log_lines[i]).left(40), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	if toast_left > 0 and toast != "":
		draw_rect(Rect2(size_px.x / 2 - 330, 92, 660, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 318, 112), toast, HORIZONTAL_ALIGNMENT_LEFT, 640, 15, COLOR_TEXT)
		draw_string(font, Vector2(size_px.x / 2 - 318, 130), toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, 640, 12, COLOR_DIM)
	if w.paused:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0, 0, 0, 0.45))
		draw_string(font, Vector2(size_px.x / 2 - 220, size_px.y / 2), "DEMO MENU STAND-IN: %s (Esc, pad B or Menu closes)" % str(w.menu_kind), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
		if w.bag_feedback != "":
			draw_string(font, Vector2(size_px.x / 2 - 220, size_px.y / 2 + 24), w.bag_feedback, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_rect(Rect2(size_px.x / 2 - 230, 186, 460, 36), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 218, 210), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " · restored at home" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_WARN)
