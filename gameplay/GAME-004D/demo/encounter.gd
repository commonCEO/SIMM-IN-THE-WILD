extends Node2D
## DEMO ONLY. A placeholder combat encounter driven by combat_rules.gd, not production art.
## Keyboard and controller input are turned into the browser's key codes and its standard
## pad layout, then combat_rules.gd runs the browser 0.6 frame (game.js:491-525, :526-579).
## Circles and lines stand in for every creature. The save lives in memory only.
##
## Browser 0.6 input: WASD or arrows move, Space down starts the action and Space up ends it
## (game.js:532, :534), 1 to 6 pick a tool, Esc pauses, I / C / K / J open the bag, B build.
## Pad: left stick moves, right stick aims, RT down and up, X swings or shoots at once, LB and
## RB change tools, View the bag, Menu pause, B closes a menu (game.js:542-576).
## Demo only: F1 to F4 presets, F5 save to memory, F9 load from memory, Tab shelter flag.

const Rules := preload("res://combat_rules.gd")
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
const DEMO_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5, KEY_F9, KEY_TAB]

const PRESET_SETUPS := [
	{"player": [1100, 1024], "tools": ["hand", "axe", "pickaxe", "bow", "torch"], "tool": "bow",
		"alien": {"x": 1070, "y": 1040, "following": true},
		"animals": [{"type": "wolf", "x": 1280, "y": 1024, "homeX": 1280, "homeY": 1024},
			{"type": "rabbit", "x": 1000, "y": 1180, "dir": 0, "timer": 3}]},
	{"scene": "cave", "player": [1024, 880], "tools": ["hand", "axe", "pickaxe", "bow", "torch"], "tool": "bow"},
	{"player": [1600, 700], "time": 299.9, "tools": ["hand", "axe", "pickaxe", "bow", "torch"], "tool": "axe",
		"gear": {"axe": true}, "fires": [{"x": 55, "y": 18, "fuel": 120}]},
	{"player": [1180, 1024], "health": 1, "invulnerable": 2, "tools": ["hand", "axe", "bow"], "tool": "hand",
		"animals": [{"type": "wolf", "x": 1215, "y": 1024, "homeX": 1280, "homeY": 1024, "chasing": true}]},
]

const COLOR_GRASS := Color("4f7a3a")
const COLOR_CAVE := Color("2a2530")
const COLOR_CAVE_FLOOR := Color("3d3546")
const COLOR_ROOM := Color("8a6a48")
const COLOR_WATER := Color("3b78a8")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_WARN := Color("f0a868")
const CREATURE_LOOK := {
	"wolf": [Color("8d8f96"), 13.0], "bear": [Color("6e4b33"), 17.0], "troll": [Color("5f7d55"), 17.0],
	"skeleton": [Color("e6e2d3"), 12.0], "rabbit": [Color("d9c8a8"), 7.0], "deer": [Color("b07a45"), 12.0],
	"fox": [Color("d9792e"), 9.0],
}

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
	_note("demo: preset F%d %s" % [i + 1, DemoText.PRESETS[i][0]])


## A world from a scenario-style setup (fixtures/scenario_runner.gd).
func load_setup(setup: Dictionary) -> void:
	var golden_ids := _item_ids()
	w = Runner.make_world(setup, golden_ids.names, golden_ids.ids)
	last_events = []
	toast = ""
	toast_left = 0.0
	queue_redraw()


func _item_ids() -> Dictionary:
	var f := FileAccess.open("res://fixtures/browser_combat.json", FileAccess.READ)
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
	if code >= KEY_F1 and code <= KEY_F4:
		load_preset(code - KEY_F1)
	elif code == KEY_F5:
		Rules.save(w)
		_note("demo: saved to memory")
	elif code == KEY_F9:
		if w.stored == null:
			_note("demo: nothing saved yet")
		else:
			Rules.reload_page(w)
			_note("demo: loaded from memory")
	elif code == KEY_TAB:
		w.terrain.sheltered = not w.terrain.sheltered
		_note("demo: shelter %s" % ("on" if w.terrain.sheltered else "off"))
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
	var tail := Rules.MSG_BAG_FULL.substr(2)
	if text.ends_with(tail):
		return DemoText.BAG_FULL_EN % text.substr(0, text.length() - tail.length())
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
	else:
		draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_GRASS)
		draw_rect(Rect2(Vector2(1504, 1088) + off, Vector2(192, 192)), COLOR_WATER)
		for b in st.buildings:
			if b.type == "fire":
				var c := Vector2((b.x + 0.5) * 32, (b.y + 0.5) * 32) + off
				draw_circle(c, 150, Color(1, 0.6, 0.2, 0.08))
				draw_circle(c, 10, Color("f08a2c") if b.get("fuel", 0) > 0 else Color("555555"))
		for a in w.animals:
			_draw_home(a, off)
	for d in st.drops:
		if bool(d.get("inCave", false)) == bool(st.get("inCave", false)) and room == null:
			draw_rect(Rect2(Vector2(d.x - 4, d.y - 4) + off, Vector2(8, 8)), Color("e8d36a"))
	if room == null and not st.get("inCave", false):
		for a in w.animals:
			_draw_creature(a.type, Vector2(a.x, a.y) + off, a.get("chasing", false), a.get("slowed", false), a.hp, a.get("calmUntil", 0) > st.worldAge)
		for z in w.zombies:
			_draw_blob(Vector2(z.x, z.y) + off, Color("7d9a6a"), 12.0, z.get("slowed", false))
	elif room == null:
		for b in w.bats:
			if b.hp > 0 and Rules._entity_cave_kind(b) == Rules._cave_kind(st):
				_draw_blob(Vector2(b.x, b.y) + off, Color("8f6bb3"), 6.0 + 2.0 * b.hp, b.get("slowed", false))
	if st.get("alien", null) != null and st.get("alienFriend", false) and room == null:
		var ac := Vector2(st.alien.x, st.alien.y) + off
		draw_circle(ac, 100 if not Rules._skill(st, "frost") else 160, Color(0.5, 0.9, 1.0, 0.07))
		draw_circle(ac, 9, Color("8fe3ef"))
	for a in w.arrows:
		var head := Vector2(a.x, a.y) + off
		var dir := Vector2(a.vx, a.vy).normalized()
		draw_line(head - dir * 14, head, Color("f6e7c1"), 2.0)
	_draw_simm(off)
	_draw_hud(size_px, font)


func _draw_home(a: Dictionary, off: Vector2) -> void:
	if Rules.HOSTILE_TYPES.has(a.type) and a.get("homeX", null) != null:
		draw_arc(Vector2(a.homeX, a.homeY) + off, 150, 0, TAU, 48, Color(1, 1, 1, 0.12), 1.0)


func _draw_creature(type: String, c: Vector2, chasing: bool, is_slowed: bool, hp: float, calm: bool) -> void:
	var look: Array = CREATURE_LOOK.get(type, [Color("aaaaaa"), 10.0])
	_draw_blob(c, look[0], look[1], is_slowed)
	if chasing:
		draw_arc(c, look[1] + 4, 0, TAU, 24, Color("e05a4a"), 2.0)
	if calm:
		draw_arc(c, look[1] + 4, 0, TAU, 24, Color("8fd0ff"), 2.0)
	draw_string(ThemeDB.fallback_font, c + Vector2(-look[1], -look[1] - 6), "%s %.2f" % [type, hp], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)


func _draw_blob(c: Vector2, color: Color, r: float, is_slowed: bool) -> void:
	draw_circle(c, r, color)
	if is_slowed:
		draw_arc(c, r + 2, 0, TAU, 20, Color("8fe3ef"), 2.0)


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	draw_arc(c, 52, 0, TAU, 48, Color(1, 1, 1, 0.18), 1.0)
	var body := Color("f3c98b")
	if w.invulnerable > 0 and int(w.elapsed * 10) % 2 == 0:
		body = Color("fff3dd")
	draw_circle(c, 11, body)
	var aim := Vector2(w.aim.x, w.aim.y)
	draw_line(c, c + aim * 30, Color("ffffff"), 2.0)
	if w.charge != null:
		var p := Rules.bow_stats(st, w.charge.time)
		draw_rect(Rect2(c + Vector2(-20, 18), Vector2(40, 5)), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(c + Vector2(-20, 18), Vector2(40 * p.power, 5)), Color("f1d793"))
		draw_arc(c, p.range, -0.05 + aim.angle(), 0.05 + aim.angle(), 6, Color("f1d793"), 2.0)


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(0, 0, size_px.x, 58), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-004D COMBAT ENCOUNTER (BROWSER 0.6 RULES) · DEMO · F%d %s" % [preset + 1, DemoText.PRESETS[preset][0]], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, COLOR_TEXT)
	var hearts := ""
	for i in Rules.max_health(st):
		hearts += "#" if i < st.health else "-"
	var tool_row := ""
	for i in Rules.TOOLS.size():
		var t: String = Rules.TOOLS[i]
		if st.tools.has(t):
			tool_row += ("[%d %s] " if i == int(w.tool) else "%d %s  ") % [i + 1, t]
	draw_string(font, Vector2(12, 42), "Hearts %s %d / %d · protection %.2f s · XP %d (level %d) · day %d %s %.1f s · %s" % [
		hearts, st.health, Rules.max_health(st), w.invulnerable, st.xp, st.level, st.day,
		"night" if st.time >= 300 else "day", st.time, tool_row], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
	var loot := []
	for k in ["meat", "fur", "fang", "cloth", "bone"]:
		if st.inventory.get(k, 0) > 0:
			loot.append("%s %d" % [k, st.inventory[k]])
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s sticks %.2f %.2f / %.2f %.2f" % [str(pad.buttons), pad.axes[0], pad.axes[1], pad.axes[2], pad.axes[3]]
	draw_string(font, Vector2(12, size_px.y - 92), "Bag: %s · ground drops %d · arrows in flight %d · shelter flag %s · %s" % [
		", ".join(loot) if loot.size() > 0 else "empty", st.drops.size(), w.arrows.size(), "on" if w.terrain.sheltered else "off", pad_text],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
	for i in log_lines.size():
		draw_string(font, Vector2(size_px.x - 330, 82 + i * 17), str(log_lines[i]).left(48), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	if toast_left > 0 and toast != "":
		draw_rect(Rect2(size_px.x / 2 - 330, 72, 660, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 318, 92), toast, HORIZONTAL_ALIGNMENT_LEFT, 640, 15, COLOR_TEXT)
		draw_string(font, Vector2(size_px.x / 2 - 318, 110), toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, 640, 12, COLOR_DIM)
	if w.paused:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0, 0, 0, 0.45))
		draw_string(font, Vector2(size_px.x / 2 - 220, size_px.y / 2), "DEMO MENU STAND-IN: %s (Esc, pad B or Menu closes)" % str(w.menu_kind), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_string(font, Vector2(size_px.x / 2 - 200, size_px.y / 2), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " · restored at home" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_WARN)
