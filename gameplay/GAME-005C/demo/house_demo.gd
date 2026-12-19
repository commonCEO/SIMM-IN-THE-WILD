extends Node2D
## DEMO ONLY. A placeholder house, building and workbench demo driven by house_rules.gd, not
## production art. Keyboard and controller input are turned into the browser's key codes and
## its standard pad layout, then house_rules.gd runs the browser 0.6 frame (game.js:882,
## :491-524), its menus (game.js:283-339) and build mode (game.js:423-455). Coloured tiles and
## circles stand in for the camp, the bench, Bronkings, the house plot, the prefab home, the
## resources, the buildings and Simm; the menu panel is drawn from the module's view rows, so
## it shows the browser's own text, order, focus and states. In build mode the tile at the
## build point is drawn green or red with the module's placement reason. The save lives in
## memory only.
##
## Browser 0.6 input: WASD or arrows move, E acts or places, B opens the build menu, Q and
## Space rotate in build mode (walls only), Esc ends build mode. In a menu: arrows or WASD
## move the focus, Enter or Space choose, PageUp and PageDown change the category, Esc
## closes. Pad: left stick moves, A acts, Y opens the build menu; in build mode the D-pad or
## right stick moves the tile, A or RT place, X rotates, B ends; in a menu the D-pad or stick
## moves the focus, A chooses, LT and RT change the category, B or Menu close. Demo only: F1
## to F4 and F6 to F8 presets, F5 save to memory, F9 load from memory, F10 hearts to 0, F11
## opens the craft tab as the tab bar does, F12 plays 60 s.

const Rules := preload("res://house_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoText := preload("res://demo/demo_text.gd")

## Godot physical keys to the browser's KeyboardEvent.code values read by game.js:525-534.
const KEY_CODES := {
	KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_ENTER: "Enter", KEY_KP_ENTER: "Enter", KEY_TAB: "Tab",
	KEY_PAGEUP: "PageUp", KEY_PAGEDOWN: "PageDown", KEY_BRACKETLEFT: "BracketLeft", KEY_BRACKETRIGHT: "BracketRight",
	KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD", KEY_E: "KeyE", KEY_B: "KeyB", KEY_Q: "KeyQ",
	KEY_C: "KeyC", KEY_I: "KeyI", KEY_J: "KeyJ", KEY_K: "KeyK", KEY_F: "KeyF", KEY_T: "KeyT", KEY_R: "KeyR",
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

const PRESET_SETUPS := [
	{"player": [1027, 960], "inventory": {"wood": 30, "stone": 20, "fiber": 12, "herbs": 6}},
	{"player": [1070, 960], "inventory": {"wood": 25, "stone": 15, "fiber": 6}},
	{"player": [940, 950], "day": 3, "time": 355, "worldAge": 1075, "home": {"level": 0, "order": {"level": 1, "readyDay": 4}}},
	{"player": [784, 1114], "aim": [0, -1], "home": {"level": 3}},
	{"player": [1200, 1060], "inventory": {"wood": 40, "stone": 10, "fiber": 12}},
	{"player": [192, 240], "home": {"level": 1}, "interior": {"id": "prefab-home"},
		"inventory": {"wood": 20, "fiber": 10, "copper": 2, "iron": 2, "glass": 2},
		"buildings": [{"type": "bed", "x": 3, "y": 3, "room": "prefab-home"}, {"type": "chest", "x": 8, "y": 3, "room": "prefab-home", "items": {"wood": 4}}]},
	{"player": [1027, 960], "inventory": {"iron": 2, "copper": 2, "fiber": 20, "herbs": 4, "wood": 10, "fang": 2, "fur": 2}},
]

const COLOR_GRASS := Color("4f7a3a")
const COLOR_WATER := Color("3c6f9a")
const COLOR_ROOM := Color("8a6a48")
const COLOR_HOUSE := Color("7a5236")
const COLOR_PLOT := Color(1, 1, 1, 0.35)
const COLOR_TREE := Color("2f5a2a")
const COLOR_STONE := Color("8a8a84")
const COLOR_BUSH := Color("a0406a")
const COLOR_OK := Color(0.4, 0.9, 0.4, 0.45)
const COLOR_BAD := Color(0.95, 0.35, 0.3, 0.45)
const COLOR_PANEL := Color(0.08, 0.07, 0.06, 0.92)
const COLOR_FOCUS := Color("f1d793")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_OFF := Color("8a8a80")
const COLOR_WARN := Color("f0a868")
const COLOR_GOOD := Color("9fd18a")
const BUILDING_COLORS := {"fire": Color("ff8a3a"), "furnace": Color("7c7470"), "chest": Color("a0743f"), "bed": Color("6b4a8e"),
	"table": Color("b08850"), "garden": Color("6b4a2e"), "stairs": Color("c0a070"), "ceiling": Color(0.9, 0.85, 0.7, 0.25),
	"beacon": Color("8fd0ff"), "boat": Color("6a4a30"), "nest": Color("9a7ab0")}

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
## The menu and cursor repeats read performance.now(); now_ms, when given, replaces the
## demo's own running clock (the route test passes the recorder's clock, frame * dt * 1000).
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
		# The recorder's 'hurt' event: the hearts go to 0 as a hit would.
		w.state.health = 0
		_note("demo: hearts to 0")
	elif code == KEY_F11:
		# The recorder's 'open' event: the craft tab of the main menu, as a click on it does.
		Rules.open_menu(w, "craft")
		_note("demo: craft tab")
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


## The tile build mode would place on and the module's answer for it, or {} out of build mode.
func build_preview() -> Dictionary:
	if w.build_type == null:
		return {}
	var at := Rules.build_point(w) if w.input_mode == "pad" and w.build_cursor != null else \
		Vector2(float(w.state.player.x) + float(w.aim.x) * Rules.AIM_REACH, float(w.state.player.y) + float(w.aim.y) * Rules.AIM_REACH)
	return Rules.placement(w, at.x, at.y)


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	var st: Dictionary = w.state
	var size_px := get_viewport_rect().size
	var off: Vector2 = size_px / 2.0 - Vector2(st.player.x, st.player.y)
	var font := ThemeDB.fallback_font
	if st.get("interior", null) != null:
		_draw_room(off, font)
	else:
		_draw_outdoors(size_px, off, font)
	for b in Rules.scene_buildings(st):
		_draw_building(b, off, font)
	var preview := build_preview()
	if not preview.is_empty():
		var r := Rect2(Vector2(preview.gx, preview.gy) * Rules.TILE + off, Vector2(Rules.TILE, Rules.TILE))
		draw_rect(r, COLOR_OK if preview.valid else COLOR_BAD)
		draw_rect(r, COLOR_TEXT, false, 1.0)
		var label: String = "%s here" % w.build_type if preview.valid else str(preview.reason)
		draw_string(font, r.position + Vector2(-60, 48), label, HORIZONTAL_ALIGNMENT_LEFT, 300, 12, COLOR_TEXT)
	_draw_simm(off)
	_draw_hud(size_px, font)
	if w.modal_open:
		_draw_menu(size_px, font)
	if toast_left > 0 and toast != "":
		var tx := 316.0 if w.modal_open else size_px.x / 2 - 330
		var tw := 424.0 if w.modal_open else 660.0
		draw_rect(Rect2(tx, 92, tw, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(tx + 12, 112), toast, HORIZONTAL_ALIGNMENT_LEFT, tw - 20, 15, COLOR_TEXT)
		draw_string(font, Vector2(tx + 12, 130), DemoText.toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, tw - 20, 12, COLOR_DIM)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_rect(Rect2(size_px.x / 2 - 230, 186, 460, 36), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 218, 210), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " \u00b7 back at camp" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_WARN)


func _draw_outdoors(size_px: Vector2, off: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_GRASS)
	var pond: Dictionary = w.terrain.pond
	draw_rect(Rect2(Vector2(pond.x0, pond.y0) + off, Vector2(pond.x1 - pond.x0, pond.y1 - pond.y0)), COLOR_WATER)
	var h := Rules.home_state(st)
	var plot := Rect2(Vector2(int(h.x) - 2, int(h.y) - 3) * Rules.TILE + off, Vector2(5, 5) * Rules.TILE)
	draw_rect(plot, COLOR_PLOT, false, 1.0)
	draw_string(font, plot.position + Vector2(4, -6), "house plot", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
	var home = Rules.prefab_house(st)
	if home != null:
		draw_rect(Rect2(Vector2((int(h.x) - 2) * 32, (int(h.y) - 3) * 32) + off, Vector2(5 * 32, 3.4 * 32)), COLOR_HOUSE)
		var door := Vector2((float(home.door.x) + 0.5) * 32, (float(home.door.y) + 1) * 32)
		draw_arc(door + off, Rules.PREFAB_REACH, 0, TAU, 32, COLOR_FOCUS, 1.5)
		draw_string(font, door + off + Vector2(-40, -64), "home level %d (E / A)" % int(h.level), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	elif h.order != null:
		draw_string(font, plot.position + Vector2(8, 80), "order: level %d ready on day %d" % [int(h.order.level), int(h.order.readyDay)], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	draw_arc(Rules.CAMP_REST + off, Rules.CAMP_REST_REACH, 0, TAU, 32, COLOR_FOCUS, 1.5)
	draw_string(font, Rules.CAMP_REST + off + Vector2(-30, -40), "rest", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	draw_rect(Rect2(Rules.BENCH + off - Vector2(16, 10), Vector2(32, 20)), Color("9a7040"))
	draw_arc(Rules.BENCH + off, Rules.BENCH_REACH, 0, TAU, 32, Color(1, 1, 1, 0.3), 1.0)
	draw_string(font, Rules.BENCH + off + Vector2(-20, -22), "bench", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	for n in Rules.NPCS:
		var c := Vector2(n.x, n.y) + off
		draw_circle(c, 10, Color("d0b0ff"))
		var label: String = "Bronkings (house service within 65 px)" if n.id == "miner" else str(n.id)
		draw_string(font, c + Vector2(-20, -16), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
		if n.id == "miner":
			draw_arc(c, Rules.BRONKINGS_REACH, 0, TAU, 32, Color(0.8, 0.7, 1.0, 0.4), 1.0)
	for r in w.resources:
		if r.removed and not r.alive:
			continue
		var c := Vector2(r.x, r.y) + off
		var col: Color = COLOR_TREE if r.type == "wood" else COLOR_STONE if r.type == "stone" else COLOR_BUSH
		if not r.alive:
			col = col.darkened(0.5)
		draw_circle(c, 14 if r.type == "wood" else 9, col)


func _draw_room(off: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(Vector2.ZERO, get_viewport_rect().size), Color("1c1712"))
	draw_rect(Rect2(Vector2(64, 64) + off, Vector2(256, 192)), COLOR_ROOM)
	draw_rect(Rect2(Vector2(64, 64) + off, Vector2(256, 192)), Color(1, 1, 1, 0.3), false, 1.0)
	draw_arc(Rules.ROOM_EXIT + off, Rules.ROOM_EXIT_REACH, 0, TAU, 32, Color(1, 1, 1, 0.3), 1.0)
	var where := "go down" if int(st.interior.level) > 0 else "go outside"
	draw_string(font, Rules.ROOM_EXIT + off + Vector2(-30, 20), where, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
	draw_string(font, Vector2(64, 50) + off, "%s \u00b7 floor %d of %d" % [st.interior.id, int(st.interior.level) + 1, maxi(1, int(Rules.home_state(st).level))], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)


func _draw_building(b: Dictionary, off: Vector2, font: Font) -> void:
	var c := Vector2((b.x + 0.5) * Rules.TILE, (b.y + 0.5) * Rules.TILE) + off
	var col: Color = BUILDING_COLORS.get(b.type, Color("d8c890"))
	if b.type == "ceiling":
		draw_rect(Rect2(c - Vector2(16, 16), Vector2(32, 32)), col)
		return
	draw_rect(Rect2(c - Vector2(12, 12), Vector2(24, 24)), col)
	var text: String = b.type
	if b.has("fuel"):
		text += " %d s" % int(ceil(float(b.fuel)))
	draw_string(font, c + Vector2(-24, -16), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	draw_circle(c, 11, Color("f3c98b"))
	draw_line(c, c + Vector2(w.aim.x, w.aim.y) * 30, Color("ffffff"), 2.0)


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	var h := Rules.home_state(st)
	draw_rect(Rect2(0, 0, size_px.x, 58), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-005C HOUSE, BUILDING AND WORKBENCH (BROWSER 0.6 RULES) \u00b7 DEMO \u00b7 %s %s" % [preset_key_name(preset), DemoText.PRESETS[preset][0]], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, COLOR_TEXT)
	var order_text := "none" if h.order == null else "level %d on day %d" % [int(h.order.level), int(h.order.readyDay)]
	var build_text := "off" if w.build_type == null else "%s, %s input%s" % [w.build_type, w.input_mode,
		"" if w.build_cursor == null else ", tile %d,%d" % [int(w.build_cursor.x), int(w.build_cursor.y)]]
	draw_string(font, Vector2(12, 42), "Day %d \u00b7 time %.1f s \u00b7 hearts %d of %d \u00b7 XP %d \u00b7 level %d \u00b7 home level %d \u00b7 order %s \u00b7 build mode %s%s" % [
		st.day, st.time, st.health, Rules.max_health(st), st.xp, st.level, int(h.level), order_text, build_text,
		" \u00b7 PAUSED BY THE MENU" if w.paused else ""], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_DIM)
	var bag := []
	for k in Rules.NAMES:
		if int(st.inventory.get(k, 0)) > 0:
			bag.append("%s %d" % [k, st.inventory[k]])
	var gear := []
	for k in st.get("gear", {}):
		gear.append(k)
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s" % str(pad.buttons)
	draw_rect(Rect2(0, size_px.y - 110, size_px.x, 110), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, size_px.y - 92), "Bag %d of %d slots: %s \u00b7 tools %s \u00b7 gear %s \u00b7 %s" % [Rules.used_slots(st), st.bagSlots,
		", ".join(bag) if bag.size() > 0 else "empty", ", ".join(st.tools), ", ".join(gear) if gear.size() > 0 else "none", pad_text],
		HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_TEXT)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 11, COLOR_DIM)
	if log_lines.size() > 0:
		draw_rect(Rect2(8, 70, 300, 12 + log_lines.size() * 17), Color(0, 0, 0, 0.55))
	for i in log_lines.size():
		draw_string(font, Vector2(16, 88 + i * 17), str(log_lines[i]).left(42), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)


## The open menu, row by row from Rules.view(w): the location note, the fuel button, the
## recipe rows and the recipe detail. The focused row has a gold frame; with nothing
## focusable the close button has it (game.js:164).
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
		for id in Rules.filter_options(w.state, info.kind):
			var on: bool = id == info.filter
			draw_rect(Rect2(fx, y, 92, 22), Color(1, 1, 1, 0.22 if on else 0.08))
			draw_string(font, Vector2(fx + 8, y + 16), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT if on else COLOR_DIM)
			fx += 98
		y += 30
	# The recipe rows scroll with the focus, nine at a time, so the detail below them fits.
	var rows: Array = Rules.view(w)
	var detail_at := rows.size()
	for i in rows.size():
		if rows[i][0] == "h3":
			detail_at = i
			break
	var recipes := []
	var focus_at := 0
	for i in detail_at:
		if rows[i][0] == "r":
			if str(rows[i][1]) == focused():
				focus_at = recipes.size()
			recipes.append(i)
	var shown := 9
	var first := clampi(focus_at - 4, 0, maxi(0, recipes.size() - shown))
	var visible := []
	for i in rows.size():
		var at := recipes.find(i)
		if at < 0 or (at >= first and at < first + shown):
			visible.append(rows[i])
		if at == first and first > 0:
			visible.insert(visible.size() - 1, ["more", "%d more above" % first])
		if at == first + shown - 1 and recipes.size() > first + shown:
			visible.append(["more", "%d more below" % (recipes.size() - first - shown)])
	for row in visible:
		match row[0]:
			"more":
				draw_string(font, Vector2(x + 10, y + 12), str(row[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_OFF)
				y += 16
			"p":
				draw_string(font, Vector2(x, y + 15), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, 480, 12, COLOR_DIM)
				y += 20
			"b":
				var r := Rect2(x, y, 480, 24)
				draw_rect(r, Color(1, 1, 1, 0.05 if row[3] else 0.14))
				draw_string(font, Vector2(x + 10, y + 17), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_OFF if row[3] else COLOR_TEXT)
				if focused() == str(row[1]):
					draw_rect(r, COLOR_FOCUS, false, 2.0)
				y += 27
			"r":
				var r := Rect2(x, y, 480, 22)
				var ok: bool = row[5] == "true"
				draw_rect(r, Color(1, 1, 1, 0.14 if ok else 0.06))
				draw_string(font, Vector2(x + 10, y + 16), "%s %s" % [row[4], row[2]], HORIZONTAL_ALIGNMENT_LEFT, 280, 13, COLOR_TEXT if ok else COLOR_DIM)
				draw_string(font, Vector2(x + 300, y + 16), str(row[3]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_GOOD if ok else COLOR_OFF)
				if focused() == str(row[1]):
					draw_rect(r, COLOR_FOCUS, false, 2.0)
				y += 24
			"h3":
				y += 4
				draw_string(font, Vector2(x, y + 16), str(row[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
				y += 22
			"m":
				var span := str(row[1])
				var cut := span.find(Rules.TXT_IN_BAG + ": ")
				if cut > 0:
					draw_string(font, Vector2(x, y + 15), span.substr(0, cut), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
					draw_string(font, Vector2(x + 150, y + 15), span.substr(cut), HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
				else:
					draw_string(font, Vector2(x, y + 15), span, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
				draw_string(font, Vector2(x + 380, y + 15), str(row[2]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_GOOD if row[3] == "enough" else COLOR_WARN)
				y += 19
	draw_string(font, Vector2(x, size_px.y - 128), str(info.hint), HORIZONTAL_ALIGNMENT_LEFT, 490, 11, COLOR_DIM)
