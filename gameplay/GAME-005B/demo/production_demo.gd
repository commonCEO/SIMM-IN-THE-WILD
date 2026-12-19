extends Node2D
## DEMO ONLY. A placeholder production and farming demo driven by production_rules.gd, not
## production art. Keyboard and controller input are turned into the browser's key codes and
## its standard pad layout, then production_rules.gd runs the browser 0.6 frame (game.js:882,
## :491-524) and its menus (game.js:283-339). Coloured tiles and circles stand in for the
## garden bed, the fire, the furnace, the chest and Simm; the menu panel is drawn from the
## module's view rows, so it shows the browser's own text, order, focus and disabled states.
## The save lives in memory only.
##
## Browser 0.6 input: WASD or arrows move, E acts. In a menu: arrows or WASD move the focus,
## Enter or Space choose, PageUp and PageDown change the category, Esc closes. Pad: left stick
## moves, A acts; in a menu the D-pad or stick moves the focus, A chooses, LT and RT change the
## category, B or Menu close. Demo only: F1 to F4 and F6 to F8 presets, F5 save to memory, F9
## load from memory, F10 hearts to 0, F11 +2 wood and meat, F12 play 60 s.

const Rules := preload("res://production_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoText := preload("res://demo/demo_text.gd")

## Godot physical keys to the browser's KeyboardEvent.code values read by game.js:525-534.
const KEY_CODES := {
	KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_ENTER: "Enter", KEY_KP_ENTER: "Enter", KEY_TAB: "Tab",
	KEY_PAGEUP: "PageUp", KEY_PAGEDOWN: "PageDown", KEY_BRACKETLEFT: "BracketLeft", KEY_BRACKETRIGHT: "BracketRight",
	KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD", KEY_E: "KeyE",
	KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight",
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
const DEMO_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5, KEY_F6, KEY_F7, KEY_F8, KEY_F9, KEY_F10, KEY_F11, KEY_F12]

const GARDEN := [28, 33]
const FIRE := [34, 33]
const FURNACE := [36, 33]
const CHEST := [32, 35]
const FAR_FIRE := [20, 40]
const PRESET_SETUPS := [
	{"player": [912, 1100], "time": 10, "worldAge": 10,
		"inventory": {"wood": 3, "meat": 1, "potato": 2, "fish": 1, "ironOre": 4, "stone": 4},
		"buildings": [{"type": "garden", "x": 28, "y": 33}, {"type": "fire", "x": 34, "y": 33, "fuel": 0},
			{"type": "furnace", "x": 36, "y": 33, "fuel": 0}, {"type": "chest", "x": 32, "y": 35, "items": {"meat": 3, "wood": 2}}]},
	{"player": [912, 1100], "time": 100, "worldAge": 300,
		"buildings": [{"type": "garden", "x": 28, "y": 33, "crop": "potato", "planted": 50}]},
	{"player": [1104, 1100], "time": 10, "worldAge": 10, "inventory": {"stone": 380, "meat": 20},
		"buildings": [{"type": "fire", "x": 34, "y": 33, "fuel": 50}]},
	{"player": [1168, 1100], "time": 10, "worldAge": 10, "skills": {"craft": 3, "smelter": 1, "mason": 1},
		"inventory": {"ironOre": 4, "stone": 4, "sand": 2, "wood": 1}, "buildings": [{"type": "furnace", "x": 36, "y": 33, "fuel": 3}]},
	{"player": [144, 180], "scene": "house", "time": 10, "worldAge": 10, "inventory": {"meat": 2},
		"buildings": [{"type": "fire", "x": 4, "y": 4, "fuel": 50, "room": "test-room"}, {"type": "fire", "x": 20, "y": 40, "fuel": 50}]},
	{"player": [940, 950], "time": 100, "worldAge": 100,
		"buildings": [{"type": "garden", "x": 28, "y": 33, "crop": "carrot", "planted": 50}, {"type": "fire", "x": 20, "y": 40, "fuel": 200}]},
	{"player": [1104, 1100], "time": 10, "worldAge": 10, "inventory": {"meat": 3, "wood": 1},
		"buildings": [{"type": "fire", "x": 34, "y": 33, "fuel": 3}]},
]

const COLOR_GRASS := Color("4f7a3a")
const COLOR_ROOM := Color("8a6a48")
const COLOR_BED := Color("6b4a2e")
const COLOR_FIRE := Color("ff8a3a")
const COLOR_FURNACE := Color("7c7470")
const COLOR_COLD := Color("5a5450")
const COLOR_CHEST := Color("a0743f")
const COLOR_PANEL := Color(0.08, 0.07, 0.06, 0.92)
const COLOR_FOCUS := Color("f1d793")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_OFF := Color("8a8a80")
const COLOR_WARN := Color("f0a868")
const COLOR_GOOD := Color("9fd18a")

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
## The menu repeat reads performance.now(); now_ms, when given, replaces the demo's own
## running clock (the route test passes the recorder's clock, frame * dt * 1000).
func tick(dt: float, now_ms := -1.0) -> void:
	_now_ms = now_ms if now_ms >= 0.0 else _now_ms + dt * 1000.0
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
	w = Runner.make_world(setup)
	last_events = []
	toast = ""
	toast_left = 0.0
	_now_ms = 0.0
	queue_redraw()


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
		# The recorders' 'hurt' event: the hearts go to 0 as a hit would.
		w.state.health = 0
		_note("demo: hearts to 0")
	elif code == KEY_F11:
		for k in ["wood", "meat"]:
			w.state.inventory[k] = int(w.state.inventory[k]) + 2
		_note("demo: +2 wood and meat")
	elif code == KEY_F12:
		for i in 3600:
			tick(1.0 / 60.0)
		_note("demo: played 60 s")
	# What the key logged (save, the welcome toast) counts with the next frame, as the
	# recorders count an event that arrives before a frame.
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


## The focused row of the open menu, as game.js marks it with pad-focused.
func focused() -> String:
	var info := Rules.menu_info(w)
	return "" if info.active == null else str(info.active)


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	var st: Dictionary = w.state
	var size_px := get_viewport_rect().size
	var off: Vector2 = size_px / 2.0 - Vector2(st.player.x, st.player.y)
	var font := ThemeDB.fallback_font
	var room = st.get("interior", null)
	if room != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color("1c1712"))
		draw_rect(Rect2(Vector2(Rules.ROOM.x0, Rules.ROOM.y0) + off, Vector2(Rules.ROOM.x1 - Rules.ROOM.x0, Rules.ROOM.y1 - Rules.ROOM.y0)), COLOR_ROOM)
		draw_arc(Rules.ROOM_EXIT + off, Rules.ROOM_EXIT_REACH, 0, TAU, 32, Color(1, 1, 1, 0.3), 1.0)
		draw_string(font, Rules.ROOM_EXIT + off + Vector2(-20, 4), "exit", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
	else:
		draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_GRASS)
		var rest := Rules.CAMP_REST + off
		draw_arc(rest, Rules.CAMP_REST_REACH, 0, TAU, 32, Color("f1d793"), 2.0)
		draw_string(font, rest + Vector2(-30, -40), "rest (E / A)", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	for b in Rules.scene_buildings(st):
		_draw_building(b, off, font)
	_draw_simm(off)
	_draw_hud(size_px, font)
	if w.modal_open:
		_draw_menu(size_px, font)
	if toast_left > 0 and toast != "":
		# Left of the menu panel while a menu is open, so the two do not overlap.
		var tx := 316.0 if w.modal_open else size_px.x / 2 - 330
		var tw := 424.0 if w.modal_open else 660.0
		draw_rect(Rect2(tx, 92, tw, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(tx + 12, 112), toast, HORIZONTAL_ALIGNMENT_LEFT, tw - 20, 15, COLOR_TEXT)
		draw_string(font, Vector2(tx + 12, 130), DemoText.toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, tw - 20, 12, COLOR_DIM)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_rect(Rect2(size_px.x / 2 - 230, 186, 460, 36), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 218, 210), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " \u00b7 back at camp" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_WARN)


func _draw_building(b: Dictionary, off: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	var c := Vector2((b.x + 0.5) * Rules.TILE, (b.y + 0.5) * Rules.TILE) + off
	match b.type:
		"garden":
			draw_arc(c, Rules.GARDEN_REACH, 0, TAU, 32, Color(1, 1, 1, 0.25), 1.0)
			draw_rect(Rect2(c - Vector2(16, 16), Vector2(32, 32)), COLOR_BED)
			if b.get("crop", null) != null:
				var p := Rules.crop_progress(st, b)
				draw_rect(Rect2(c + Vector2(-14, 6), Vector2(28 * p, 6)), COLOR_GOOD)
				draw_string(font, c + Vector2(-60, -24), Rules.garden_description(st, b), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
			else:
				draw_string(font, c + Vector2(-26, -24), "empty bed", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
		"fire", "furnace":
			var fuel := float(b.get("fuel", 0.0))
			draw_arc(c, Rules.STATION_REACH if st.get("interior", null) == null else Rules.ROOM_REACH, 0, TAU, 32, Color(1, 1, 1, 0.25), 1.0)
			var lit := COLOR_FIRE if b.type == "fire" else COLOR_FURNACE
			draw_circle(c, 14, lit if fuel > 0 else COLOR_COLD)
			draw_string(font, c + Vector2(-34, -22), "%s %d s" % [b.type, int(ceil(fuel))], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
		"chest":
			draw_rect(Rect2(c - Vector2(12, 10), Vector2(24, 20)), COLOR_CHEST)
			var items := []
			for k in b.get("items", {}):
				if int(b.items[k]) > 0:
					items.append("%s %d" % [k, int(b.items[k])])
			draw_string(font, c + Vector2(-30, 26), "chest: " + (", ".join(items) if items.size() > 0 else "empty"), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	draw_circle(c, 11, Color("f3c98b"))
	draw_line(c, c + Vector2(w.aim.x, w.aim.y) * 30, Color("ffffff"), 2.0)


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(0, 0, size_px.x, 58), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-005B PRODUCTION AND FARMING (BROWSER 0.6 RULES) \u00b7 DEMO \u00b7 %s %s" % [preset_key_name(preset), DemoText.PRESETS[preset][0]], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, COLOR_TEXT)
	draw_string(font, Vector2(12, 42), "Day %d \u00b7 time %.1f s (%s) \u00b7 world age %.2f \u00b7 hearts %d \u00b7 XP %d \u00b7 level %d \u00b7 points %d \u00b7 harvests %d \u00b7 autosave in %.1f s%s" % [
		st.day, st.time, "night" if st.time >= Rules.NIGHT_START else "daytime", st.worldAge, st.health, st.xp, st.level, st.points,
		st.harvested, maxf(0.0, Rules.AUTOSAVE_AFTER - w.autosave), " \u00b7 PAUSED BY THE MENU" if w.paused else ""],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
	var bag := []
	for k in Rules.ITEMS:
		if int(st.inventory.get(k, 0)) > 0:
			bag.append("%s %d" % [k, st.inventory[k]])
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s" % str(pad.buttons)
	draw_rect(Rect2(0, size_px.y - 110, size_px.x, 110), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, size_px.y - 92), "Bag %d of %d slots: %s \u00b7 %s" % [Rules.used_slots(st), st.bagSlots, ", ".join(bag) if bag.size() > 0 else "empty", pad_text],
		HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_TEXT)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 12, COLOR_DIM)
	if log_lines.size() > 0:
		draw_rect(Rect2(8, 70, 300, 12 + log_lines.size() * 17), Color(0, 0, 0, 0.55))
	for i in log_lines.size():
		draw_string(font, Vector2(16, 88 + i * 17), str(log_lines[i]).left(42), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)


## The open menu, row by row from Rules.view(w): notes, progress, buttons, recipe rows and
## the recipe detail. The focused row has a gold frame; with nothing focusable the close
## button has it (game.js:164).
func _draw_menu(size_px: Vector2, font: Font) -> void:
	var info := Rules.menu_info(w)
	var x := size_px.x - 520.0
	var y := 70.0
	draw_rect(Rect2(x - 12, y - 4, 512, size_px.y - 190), COLOR_PANEL)
	draw_string(font, Vector2(x, y + 14), str(info.eyebrow), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_WARN)
	draw_string(font, Vector2(x, y + 36), str(info.title), HORIZONTAL_ALIGNMENT_LEFT, -1, 20, COLOR_TEXT)
	var close := Rect2(x + 452, y + 4, 36, 28)
	draw_rect(close, Color(1, 1, 1, 0.1))
	draw_string(font, close.position + Vector2(13, 19), "x", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
	if focused() == "close":
		draw_rect(close, COLOR_FOCUS, false, 2.0)
	y += 52
	if info.filter != null:
		var fx := x
		for id in Rules.FILTERS:
			var on: bool = id == info.filter
			draw_rect(Rect2(fx, y, 80, 22), Color(1, 1, 1, 0.22 if on else 0.08))
			draw_string(font, Vector2(fx + 8, y + 16), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT if on else COLOR_DIM)
			fx += 86
		y += 30
	for row in Rules.view(w):
		match row[0]:
			"p":
				draw_string(font, Vector2(x, y + 15), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, 480, 13, COLOR_DIM)
				y += 22
			"progress":
				draw_rect(Rect2(x, y + 4, 300, 10), Color(1, 1, 1, 0.15))
				draw_rect(Rect2(x, y + 4, 300 * float(row[1]), 10), COLOR_GOOD)
				y += 20
			"b":
				var r := Rect2(x, y, 480, 28)
				draw_rect(r, Color(1, 1, 1, 0.05 if row[3] else 0.14))
				draw_string(font, Vector2(x + 10, y + 19), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_OFF if row[3] else COLOR_TEXT)
				if focused() == str(row[1]):
					draw_rect(r, COLOR_FOCUS, false, 2.0)
				y += 32
			"r":
				var r := Rect2(x, y, 480, 30)
				var ok: bool = row[5] == "true"
				draw_rect(r, Color(1, 1, 1, 0.14 if ok else 0.06))
				draw_string(font, Vector2(x + 10, y + 20), "%s %s" % [row[4], row[2]], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT if ok else COLOR_DIM)
				draw_string(font, Vector2(x + 300, y + 20), str(row[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_GOOD if ok else COLOR_OFF)
				if focused() == str(row[1]):
					draw_rect(r, COLOR_FOCUS, false, 2.0)
				y += 34
			"h3":
				y += 6
				draw_string(font, Vector2(x, y + 18), str(row[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
				y += 26
			"m":
				# The browser shows the name with the bag and chest counts in a <small> under
				# it; the row keeps the joined text, so the demo splits it before "Kotis: ".
				var span := str(row[1])
				var cut := span.find(Rules.TXT_IN_BAG + ": ")
				if cut > 0:
					draw_string(font, Vector2(x, y + 15), span.substr(0, cut), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
					draw_string(font, Vector2(x + 150, y + 15), span.substr(cut), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
				else:
					draw_string(font, Vector2(x, y + 15), span, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
				draw_string(font, Vector2(x + 380, y + 15), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_GOOD if row[3] == "enough" else COLOR_WARN)
				y += 20
	draw_string(font, Vector2(x, size_px.y - 132), str(info.hint), HORIZONTAL_ALIGNMENT_LEFT, 490, 11, COLOR_DIM)
