extends Node2D
## DEMO ONLY. A placeholder Nups scene driven by nups_rules.gd, not production art.
## Keyboard and controller input are turned into the browser's key codes and its standard
## pad layout. Circles and rectangles stand in for everything. The save lives in memory only.
##
## Simm's walking here is a short demo copy of game.js:495-502 (105 px/s, 85 in a boat,
## one axis at a time, the aim follows the walk unless the right stick aims); GAME-004 and
## GAME-004D own the real movement. Everything about Nups comes from nups_rules.gd.
##
## Browser 0.6 input: WASD or arrows move, E greets, T commands Nups, B opens the build
## menu, Esc closes a menu or leaves build mode (game.js:525-532). Pad: left stick moves,
## right stick aims, A greets, B closes a menu, else leaves build mode, else commands Nups,
## Y opens the build menu, Menu pauses (game.js:542-573).
## Demo only: F1 to F4, F11 and F12 presets, F5 save, F9 load, F6 and F7 the forest and
## volcano caves, F8 the house, F10 sets the hearts to 0, Tab turns build mode on, Delete
## takes one full stack out of the bag (a stand-in for the bag menu).
## E and pad A act on the target that nups_rules.gd chooses, as 0.6 does; the ring and the
## HUD line show it. The six NPCs stand where 0.6 puts them; trees appear only in F11.

const Rules := preload("res://nups_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoText := preload("res://demo/demo_text.gd")

## Godot physical keys to the browser's KeyboardEvent.code values read by game.js:525-534.
const KEY_CODES := {
	KEY_ESCAPE: "Escape", KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD",
	KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight",
	KEY_E: "KeyE", KEY_T: "KeyT", KEY_B: "KeyB",
}
## Godot joypad buttons to the standard Gamepad API indices game.js reads.
const PAD_BUTTONS := {
	JOY_BUTTON_A: 0, JOY_BUTTON_B: 1, JOY_BUTTON_X: 2, JOY_BUTTON_Y: 3,
	JOY_BUTTON_LEFT_SHOULDER: 4, JOY_BUTTON_RIGHT_SHOULDER: 5, JOY_BUTTON_BACK: 8, JOY_BUTTON_START: 9,
}
const STICK_AXES := {JOY_AXIS_LEFT_X: 0, JOY_AXIS_LEFT_Y: 1, JOY_AXIS_RIGHT_X: 2, JOY_AXIS_RIGHT_Y: 3}
## Godot reports the triggers as axes; the Gamepad API calls them buttons 6 and 7,
## held above 0.25 (game.js:547).
const TRIGGER_AXES := {JOY_AXIS_TRIGGER_LEFT: 6, JOY_AXIS_TRIGGER_RIGHT: 7}
const TRIGGER_DOWN := 0.25
const STICK_DEAD := 0.18   # game.js:574
const AIM_DEAD := 0.2      # game.js:573
const DEMO_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5, KEY_F6, KEY_F7, KEY_F8, KEY_F9, KEY_F10, KEY_F11, KEY_F12, KEY_TAB, KEY_DELETE]
const PRESET_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F11, KEY_F12]
const HOUSE_EXIT := {"x": 1032, "y": 1018}
const NEST_TILE := [34, 31]

const PRESET_SETUPS := [
	{"player": [1300, 900], "time": 50, "meteorArrived": false, "friend": false},
	{"player": [1450, 1040], "alien": {"x": 1422, "y": 1040, "following": true}},
	{"player": [1000, 960], "alien": {"x": 1100, "y": 900, "following": false}, "nests": [NEST_TILE],
		"skills": {"star": 3, "helper": 1}},
	{"player": [2600, 1000], "alien": {"x": 2502, "y": 1000, "following": true}, "boat": true},
	{"player": [1120, 990], "alien": {"x": 1092, "y": 990, "following": true}, "resources": [["wood", 1150, 990]]},
	{"player": [1080, 900], "alien": {"x": 1100, "y": 900, "following": false}, "nests": [NEST_TILE],
		"skills": {"star": 3}, "inventory": {"wood": 400}},
]

const COLOR_GRASS := Color("4f7a3a")
const COLOR_CAVE := Color("2a2530")
const COLOR_CAVE_FLOOR := Color("3d3546")
const COLOR_VOLCANO_FLOOR := Color("4a3030")
const COLOR_ROOM := Color("8a6a48")
const COLOR_WATER := Color("3b78a8")
const COLOR_SEA := Color("2c5f8a")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_NUPS := Color("a5d0b5")

var w: Dictionary
var preset := 0
var auto_frames := true
var last_events: Array = []
var log_lines: Array = []
var toast := ""
var toast_left := 0.0
var _keys := {}
var _pad_on := false
var _pad_buttons := {}
var _pad_axes := [0.0, 0.0, 0.0, 0.0]
var _pad_triggers := {}


func _ready() -> void:
	load_preset(0)
	if Input.get_connected_joypads().size() > 0:
		_pad_on = true
	Input.joy_connection_changed.connect(_on_joy_connection)


func _process(delta: float) -> void:
	if auto_frames:
		tick(minf(delta, 0.05))


## One browser frame: the pad (game.js:542-575), Simm's walk, then the Nups part of
## update(). Tests call this.
func tick(dt: float) -> void:
	var pad = pad_state()
	var was_paused: bool = w.paused
	Rules.read_pad(w, pad)
	_after_rules(was_paused)
	# game.js:574: the right stick aims while no menu is open and build mode is off.
	var aimed := false
	if pad != null:
		var ax: float = pad.axes[2]
		var ay: float = pad.axes[3]
		aimed = Rules.hypot(ax, ay) > AIM_DEAD
		if aimed and not w.paused and w.build_type == null:
			var n := Rules.hypot(ax, ay)
			w.aim = {"x": ax / n, "y": ay / n}
	if Rules.can_move(w):
		_walk(dt, pad, aimed)
	var had_death: bool = w.death != null
	Rules.step(w, dt)
	# game.js:471: the defeat starts with no keys held.
	if w.death != null and not had_death:
		_keys.clear()
	last_events = w.log.duplicate()
	w.log.clear()
	for e in last_events:
		_note(str(e))
	toast_left = maxf(0.0, toast_left - dt)
	queue_redraw()


## Opening a menu empties the held keys (game.js:285).
func _after_rules(was_paused: bool) -> void:
	if w.paused and not was_paused:
		_keys.clear()


## Demo copy of game.js:495-502 with the camera unturned and no cliffs. While the right
## stick aims, the walk leaves the aim alone.
func _walk(dt: float, pad, aimed: bool) -> void:
	var st: Dictionary = w.state
	var dx := (1.0 if _keys.get("KeyD", false) or _keys.get("ArrowRight", false) else 0.0) - (1.0 if _keys.get("KeyA", false) or _keys.get("ArrowLeft", false) else 0.0)
	var dy := (1.0 if _keys.get("KeyS", false) or _keys.get("ArrowDown", false) else 0.0) - (1.0 if _keys.get("KeyW", false) or _keys.get("ArrowUp", false) else 0.0)
	if pad != null:
		dx += pad.axes[0] if absf(pad.axes[0]) > STICK_DEAD else 0.0
		dy += pad.axes[1] if absf(pad.axes[1]) > STICK_DEAD else 0.0
	var n := Rules.hypot(dx, dy)
	if n <= 0:
		return
	if n > 1:
		dx /= n
		dy /= n
	var speed := (85.0 if st.get("boatId", null) != null else 105.0) * (1.5 if st.effects.get("speed", 0) > 0 else 1.0)
	var nx: float = st.player.x + dx * speed * dt
	var ny: float = st.player.y + dy * speed * dt
	if not Rules.blocked(w, nx, st.player.y):
		st.player.x = nx
	if not Rules.blocked(w, st.player.x, ny):
		st.player.y = ny
	if not aimed:
		var length := Rules.hypot(dx, dy)
		w.aim = {"x": dx / length, "y": dy / length}


## The pad as game.js reads it: null with no pad, else pressed standard indices and four axes.
func pad_state():
	if not _pad_on:
		return null
	var pressed := []
	for b in _pad_buttons:
		if _pad_buttons[b]:
			pressed.append(b)
	for a in TRIGGER_AXES:
		if _pad_triggers.get(TRIGGER_AXES[a], 0.0) > TRIGGER_DOWN:
			pressed.append(TRIGGER_AXES[a])
	pressed.sort()
	return {"buttons": pressed, "axes": _pad_axes.duplicate()}


func load_preset(i: int) -> void:
	preset = i
	var setup: Dictionary = PRESET_SETUPS[i].duplicate(true)
	setup.merge({"aim": [1, 0], "time": setup.get("time", 100)}, false)
	var ids := _item_ids()
	w = Runner.make_world(setup, ids.names, ids.ids)
	if setup.get("boat", false):
		w.state.boatId = "demo-boat"
	_keys.clear()
	last_events = []
	toast = ""
	toast_left = 0.0
	log_lines.clear()
	_note("demo: preset %s %s" % [OS.get_keycode_string(PRESET_KEYS[i]), DemoText.PRESETS[i][0]])
	queue_redraw()


func _item_ids() -> Dictionary:
	var f := FileAccess.open("res://fixtures/browser_nups.json", FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text()) if f != null else null
	if d is Dictionary:
		return {"names": d.names, "ids": d.item_ids}
	return {"names": {}, "ids": ["star", "berries", "wood"]}


func _on_joy_connection(_device: int, connected: bool) -> void:
	joy_connection(connected)


## A pad appears or goes away. With no pad game.js forgets the previous buttons (game.js:545).
func joy_connection(connected: bool) -> void:
	_pad_on = connected
	if not connected:
		_pad_buttons.clear()
		_pad_triggers.clear()
		_pad_axes = [0.0, 0.0, 0.0, 0.0]


## A lost window focus empties the held keys and saves (game.js:535).
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and w != null and not w.is_empty():
		_keys.clear()
		Rules.save(w)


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
		var name: String = KEY_CODES[code]
		if ev.pressed:
			# game.js:526-528: a modifier or a key repeat is ignored, any other press is held,
			# even while a menu is open.
			var modifier: bool = ev.ctrl_pressed or ev.meta_pressed or ev.alt_pressed
			if not ev.echo and not modifier:
				_keys[name] = true
			var was_paused: bool = w.paused
			Rules.key_down(w, name, ev.echo, modifier)
			_after_rules(was_paused)
		else:
			_keys.erase(name)
		return true
	if ev is InputEventJoypadButton:
		_pad_on = true
		if PAD_BUTTONS.has(ev.button_index):
			_pad_buttons[PAD_BUTTONS[ev.button_index]] = ev.pressed
			return true
		return false
	if ev is InputEventJoypadMotion:
		_pad_on = true
		if STICK_AXES.has(ev.axis):
			_pad_axes[STICK_AXES[ev.axis]] = ev.axis_value
			return true
		if TRIGGER_AXES.has(ev.axis):
			_pad_triggers[TRIGGER_AXES[ev.axis]] = ev.axis_value
			return true
		return false
	return false


func _demo_key(code: int) -> void:
	var st: Dictionary = w.state
	if PRESET_KEYS.has(code):
		load_preset(PRESET_KEYS.find(code))
	elif code == KEY_DELETE:
		_free_slot()
	elif code == KEY_F5:
		Rules.save(w)
		_note("demo: saved to memory")
	elif code == KEY_F9:
		if w.stored == null:
			_note("demo: nothing saved yet")
		else:
			Rules.reload_page(w)
			_keys.clear()
			_note("demo: loaded from memory")
	elif code == KEY_F6 or code == KEY_F7:
		if st.get("interior", null) != null:
			_note("demo: leave the house first")
		elif st.get("inCave", false):
			Rules.exit_cave(w)
		else:
			st.boatId = null
			Rules.enter_cave(w, code == KEY_F7)
	elif code == KEY_F8:
		if st.get("interior", null) != null:
			Rules.leave_house(w)
		elif st.get("inCave", false):
			_note("demo: leave the cave first")
		else:
			Rules.enter_house(w, "demo-room", HOUSE_EXIT.duplicate())
	elif code == KEY_F10:
		st.health = 0
	elif code == KEY_TAB:
		w.build_type = "fire" if w.build_type == null else null
		_note("demo: build mode %s" % ("on" if w.build_type != null else "off"))
	queue_redraw()


## Demo only: one full stack (or what is left) of the item the bag holds most of goes away.
func _free_slot() -> void:
	var inv: Dictionary = w.state.inventory
	var most := ""
	for k in inv:
		if int(inv[k]) > 0 and (most == "" or int(inv[k]) > int(inv[most])):
			most = k
	if most == "":
		_note("demo: the bag is empty")
		return
	var n := mini(int(inv[most]), Rules.STACK_SIZE)
	inv[most] = int(inv[most]) - n
	_note("demo: took %d %s out of the bag" % [n, most])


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
		var floor_color := COLOR_VOLCANO_FLOOR if st.get("caveKind", null) == "volcano" else COLOR_CAVE_FLOOR
		draw_rect(Rect2(Vector2(64, 64) + off, Vector2(2176, 1536)), floor_color)
		draw_rect(Rect2(Vector2(1152, 768) + off, Vector2(64, 64)), COLOR_CAVE)
	else:
		draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_GRASS)
		draw_rect(Rect2(Vector2(1504, 1088) + off, Vector2(192, 192)), COLOR_WATER)
		draw_string(font, Vector2(1580, 1184) + off, "pond", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
		draw_rect(Rect2(Vector2(2560, 640) + off, Vector2(320, 960)), COLOR_SEA)
		draw_string(font, Vector2(2700, 1120) + off, "sea", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
		draw_circle(Vector2(Rules.CAVE) + off, 18, Color("221d26"))
		draw_string(font, Vector2(Rules.CAVE) + off + Vector2(-30, -24), "cave (F6)", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
		if st.get("meteorArrived", false):
			draw_circle(Vector2(Rules.METEOR) + off, 16, Color("8a7c62"))
			draw_string(font, Vector2(Rules.METEOR) + off + Vector2(-22, -22), "meteor", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
			var g := Vector2(Rules.METEOR) + Vector2(Rules.GREET_OFFSET, Rules.GREET_OFFSET) + off
			if not st.get("alienFriend", false):
				draw_arc(g, Rules.GREET_RANGE, 0, TAU, 48, Color(1, 1, 0.7, 0.25), 1.0)
		if w.meteor_fall != null:
			var t: float = w.meteor_fall.time / Rules.METEOR_FALL
			var head := Vector2(Rules.METEOR) + off - Vector2(180, 240) * (1.0 - t)
			draw_line(head - Vector2(54, 72), head, Color("ffe6a2"), 5.0)
			draw_circle(head, 7, Color("fff4cf"))
		draw_string(font, Vector2(Rules.BASE.x + 35, Rules.BASE.y) + off + Vector2(-26, -12), "workbench", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
		draw_rect(Rect2(Vector2(Rules.BASE.x + 35, Rules.BASE.y) + off - Vector2(10, 6), Vector2(20, 12)), Color("7a5a3a"))
		draw_string(font, Vector2(Rules.BASE.x - 55, Rules.BASE.y + 6) + off + Vector2(-26, -12), "camp rest", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
		draw_rect(Rect2(Vector2(Rules.BASE.x - 55, Rules.BASE.y + 6) + off - Vector2(10, 6), Vector2(20, 12)), Color("6a4a8a"))
		for n in Rules.NPCS:
			var nc := Vector2(n.x, n.y) + off
			draw_circle(nc, 11, Color("d9a46b"))
			draw_string(font, nc + Vector2(-24, -16), DemoText.NPC_NAMES[n.id], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
		for r in w.resources:
			if not r.get("inCave", false):
				draw_circle(Vector2(r.x, r.y) + off, 13, Color("2f5a2a"))
				draw_string(font, Vector2(r.x, r.y) + off + Vector2(-10, 26), "tree", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
		for b in st.buildings:
			if b.type == "nest":
				var c := Vector2((b.x + 0.5) * 32, (b.y + 0.5) * 32) + off
				draw_arc(c, Rules.NEST_RANGE, 0, TAU, 48, Color(1, 0.9, 0.5, 0.2), 1.0)
				draw_rect(Rect2(c - Vector2(12, 8), Vector2(24, 16)), Color("b08a58"))
				draw_string(font, c + Vector2(-14, 24), "nest", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	for d in st.drops:
		if bool(d.get("inCave", false)) == bool(st.get("inCave", false)) and room == null:
			draw_rect(Rect2(Vector2(d.x - 4, d.y - 4) + off, Vector2(8, 8)), Color("e8d36a"))
	if Rules.visible(w):
		var friend: bool = st.get("alienFriend", false)
		var a := Vector2(st.alien.x, st.alien.y) if friend else Vector2(Rules.METEOR) + Vector2(Rules.GREET_OFFSET, Rules.GREET_OFFSET)
		var ac := a + off
		if friend and Rules._following(st):
			draw_arc(ac, Rules.FROST_SLOW_RANGE if Rules._skill(st, "frost") else Rules.SLOW_RANGE, 0, TAU, 48, Color(0.5, 0.9, 1.0, 0.25), 1.0)
		draw_circle(ac, 10, COLOR_NUPS)
		draw_circle(ac + Vector2(-3, -2), 2, Color("27394a"))
		draw_circle(ac + Vector2(3, -2), 2, Color("27394a"))
		var label := "waiting for a greeting"
		if friend and Rules._following(st):
			label = "following"
		elif friend and float(st.get("alienWork", 0)) > 0:
			label = "at the nest, %.1f of %.1f s" % [float(st.alienWork), Rules.NEST_PERIOD / (1 + Rules._skill(st, "star") * Rules.NEST_STAR_STEP)]
		elif friend:
			label = "waiting"
		draw_string(font, ac + Vector2(-30, 26), "Nups: " + label, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	if w.target != null and not w.paused:
		draw_arc(Vector2(w.target.x, w.target.y) + off, 20, 0, TAU, 32, Color(1, 1, 1, 0.8), 2.0)
	_draw_simm(off)
	_draw_hud(size_px, font)


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	if st.get("alienFriend", false) and not Rules._following(st):
		draw_arc(c, Rules.CALL_RANGE, 0, TAU, 48, Color(1, 1, 1, 0.18), 1.0)
	if st.get("boatId", null) != null:
		draw_rect(Rect2(c - Vector2(18, 8), Vector2(36, 16)), Color("8a5a30"))
	draw_circle(c, 11, Color("f3c98b"))
	var aim := Vector2(w.aim.x, w.aim.y)
	draw_line(c, c + aim * 30, Color("ffffff"), 2.0)
	if st.get("alienFriend", false) and Rules._following(st):
		draw_circle(c - aim * Rules.FOLLOW_BEHIND, 3, Color(1, 1, 1, 0.5))


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	draw_rect(Rect2(0, 0, size_px.x, 58), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-004E NUPS (BROWSER 0.6 RULES) · DEMO · %s %s · %s" % [OS.get_keycode_string(PRESET_KEYS[preset]), DemoText.PRESETS[preset][0], DemoText.PRESETS[preset][1]], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 14, COLOR_TEXT)
	var scene := "house" if st.get("interior", null) != null else ("%s cave" % Rules._cave_kind(st) if st.get("inCave", false) else ("boat" if st.get("boatId", null) != null else "outside"))
	var nups := "not met" if not st.get("alienFriend", false) else "%s, %s, %.0f px away" % [
		"following" if Rules._following(st) else "waiting",
		"in a cave" if st.alien.get("inCave", false) else "outside",
		Rules.hypot(st.alien.x - st.player.x, st.alien.y - st.player.y)]
	draw_string(font, Vector2(12, 42), "Simm %s · Nups %s · star metal %d · berries %d · XP %d level %d · day %d %.1f s · meteor %s · build %s" % [
		scene, nups, st.inventory.get("star", 0), st.inventory.get("berries", 0), st.xp, st.level, st.day, st.time,
		"landed" if st.get("meteorArrived", false) else "not yet", "off" if w.build_type == null else str(w.build_type)], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_DIM)
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s sticks %.2f %.2f / %.2f %.2f" % [str(pad.buttons), pad.axes[0], pad.axes[1], pad.axes[2], pad.axes[3]]
	var target := "nothing (E jumps)"
	if w.target != null:
		target = DemoText.NPC_NAMES[w.target.ref] if w.target.kind == "npc" else str(w.target.kind)
	draw_string(font, Vector2(12, size_px.y - 92), "E / A target: %s · tool %s · bag slots %d of %d · ground drops %d · %s" % [
		target, Rules.TOOLS[w.tool], Rules.used_slots(st), int(st.bagSlots), st.drops.size(), pad_text], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
	for i in log_lines.size():
		draw_string(font, Vector2(size_px.x - 330, 140 + i * 17), str(log_lines[i]).left(48), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	if toast_left > 0 and toast != "":
		draw_rect(Rect2(size_px.x / 2 - 330, 72, 660, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 318, 92), toast, HORIZONTAL_ALIGNMENT_LEFT, 640, 15, COLOR_TEXT)
		draw_string(font, Vector2(size_px.x / 2 - 318, 110), toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, 640, 12, COLOR_DIM)
	if w.paused:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0, 0, 0, 0.45))
		draw_string(font, Vector2(size_px.x / 2 - 220, size_px.y / 2), "DEMO MENU STAND-IN: %s (Esc, pad B or Menu closes)" % str(w.menu_kind), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_string(font, Vector2(size_px.x / 2 - 200, size_px.y / 2), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " · restored at camp" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_TEXT)
