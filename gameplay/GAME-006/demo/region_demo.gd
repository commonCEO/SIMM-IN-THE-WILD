extends Node2D
## DEMO ONLY. A placeholder region encounter: Karjon's request for three skeleton bones,
## the fight on the snow side, a defeat and the return, the one-time hand-in, and the whale
## game at sea. Circles, boxes and text stand in for every model. The save lives in memory.
##
## Keyboard and controller input become the browser's key codes and its standard pad
## layout; region_rules.gd then runs the 0.6 frame with combat_rules.gd (GAME-004D's module,
## copied unchanged). Browser 0.6 input: WASD or arrows move, Space swings, E talks or picks
## up, Enter or Space press the focused menu button, Esc closes. Pad: left stick moves, X or
## RT swings, A talks, picks up and presses the menu button, RT held moves the whale marker,
## B closes. With the rod (key 6, or LB / RB): Space, X or RT casts, the same again
## puts it away. Demo only: F1 to F4, F7, F11, F12, G and H presets, F6 and F8 the
## opt-in presets, F10 switches the family placeholders on the running world, P
## places a boat, F5 save to memory, F9 load from memory.

const Rules := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Worlds := preload("res://fixtures/worlds.gd")
const RealTerrain := preload("res://fixtures/real_terrain.gd")
const DemoText := preload("res://demo/demo_text.gd")

const KEY_CODES := {
	KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_ENTER: "Enter",
	KEY_1: "Digit1", KEY_2: "Digit2", KEY_3: "Digit3", KEY_4: "Digit4", KEY_5: "Digit5", KEY_6: "Digit6",
	KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD",
	KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight",
	KEY_E: "KeyE", KEY_R: "KeyR", KEY_C: "KeyC", KEY_K: "KeyK", KEY_I: "KeyI", KEY_J: "KeyJ",
	KEY_B: "KeyB", KEY_T: "KeyT", KEY_F: "KeyF",
}
const PAD_BUTTONS := {
	JOY_BUTTON_A: 0, JOY_BUTTON_B: 1, JOY_BUTTON_X: 2, JOY_BUTTON_Y: 3,
	JOY_BUTTON_LEFT_SHOULDER: 4, JOY_BUTTON_RIGHT_SHOULDER: 5, JOY_BUTTON_BACK: 8, JOY_BUTTON_START: 9,
	JOY_BUTTON_LEFT_STICK: 10, JOY_BUTTON_RIGHT_STICK: 11,
	JOY_BUTTON_DPAD_UP: 12, JOY_BUTTON_DPAD_DOWN: 13, JOY_BUTTON_DPAD_LEFT: 14, JOY_BUTTON_DPAD_RIGHT: 15,
}
const TRIGGER_BUTTONS := {JOY_AXIS_TRIGGER_LEFT: 6, JOY_AXIS_TRIGGER_RIGHT: 7}
const STICK_AXES := {JOY_AXIS_LEFT_X: 0, JOY_AXIS_LEFT_Y: 1, JOY_AXIS_RIGHT_X: 2, JOY_AXIS_RIGHT_Y: 3}
const TRIGGER_DOWN := 0.25
const DEMO_KEYS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4, KEY_F5, KEY_F6, KEY_F7, KEY_F8, KEY_F9, KEY_F10, KEY_F11, KEY_F12, KEY_P, KEY_G, KEY_H]
const PRESET_KEYS := ["F1", "F2", "F3", "F4", "F6", "F7", "F8", "F11", "F12", "G", "H"]
const OPT_IN_PRESETS := [4, 6]

const COLOR_GRASS := Color("4f7a3a")
const COLOR_SNOW := Color("d9e2e6")
const COLOR_SEA := Color("2f6f9c")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("c9cdbd")
const COLOR_WARN := Color("f0a868")
const COLOR_PROPOSED := Color("e59be8")
const CREATURE_LOOK := {
	"wolf": [Color("8d8f96"), 13.0], "bear": [Color("6e4b33"), 17.0], "troll": [Color("5f7d55"), 17.0],
	"skeleton": [Color("f4f0e0"), 12.0],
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


## One browser frame (game.js:882). Tests call this.
func tick(dt: float) -> void:
	_now_ms += dt * 1000.0
	Region.frame(w, dt, pad_state(), _now_ms)
	_drain_log()
	toast_left = maxf(0.0, toast_left - dt)
	queue_redraw()


func _drain_log() -> void:
	last_events = w.log.duplicate()
	w.log.clear()
	for e in last_events:
		_note(str(e))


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
	w = Worlds.preset(i)
	log_lines.clear()
	toast = ""
	toast_left = 0.0
	_note("demo: preset %s %s" % [PRESET_KEYS[i], Worlds.PRESETS[i].name])
	queue_redraw()


func _on_joy_connection(_device: int, connected: bool) -> void:
	joy_connection(connected)


func joy_connection(connected: bool) -> void:
	_pad_on = connected
	if not connected:
		_pad_buttons.clear()
		_pad_axes = [0.0, 0.0, 0.0, 0.0]


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and not w.is_empty():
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
			Region.key_down(w, KEY_CODES[code], ev.echo)
		else:
			Region.key_up(w, KEY_CODES[code])
		_drain_log()
		queue_redraw()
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
	elif code == KEY_F6:
		load_preset(4)
	elif code == KEY_F7:
		load_preset(5)
	elif code == KEY_F8:
		load_preset(6)
	elif code == KEY_F11:
		load_preset(7)
	elif code == KEY_F12:
		load_preset(8)
	elif code == KEY_G:
		load_preset(9)
	elif code == KEY_H:
		load_preset(10)
	elif code == KEY_P:
		var p: Dictionary = w.state.player
		_note("demo: P places a boat on tile (%d, %d)" % [floori(p.x / 32) + 1, floori(p.y / 32)])
		Region.place_boat(w, floori(p.x / 32) + 1, floori(p.y / 32))
		_drain_log()
	elif code == KEY_F10:
		Region.apply_family_placeholders(w, not w.region.family_opt_in)
		_note("demo: family placeholders %s" % ("ON (opt-in)" if w.region.family_opt_in else "OFF"))
	elif code == KEY_F5:
		Rules.save(w)
		_drain_log()
		_note("demo: saved to memory")
	elif code == KEY_F9:
		if w.stored == null:
			_note("demo: nothing saved yet")
		else:
			Region.reload_world(w)
			_drain_log()
			_note("demo: loaded from memory")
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


static func toast_english(text: String) -> String:
	if DemoText.TOAST_EN.has(text):
		return DemoText.TOAST_EN[text]
	var tail := Rules.MSG_BAG_FULL.substr(2)
	if text.ends_with(tail):
		return DemoText.BAG_FULL_EN % text.substr(0, text.length() - tail.length())
	return ""


## What the HUD reports, for the panel and the tests.
func status() -> Dictionary:
	var st: Dictionary = w.state
	var skeletons := []
	for a in w.animals:
		if a.type == "skeleton":
			skeletons.append(a.hp)
	var ground_bones := 0
	for d in st.drops:
		if d.id == "bone":
			ground_bones += d.amount
	return {"bones": st.inventory.get("bone", 0), "ground_bones": ground_bones, "skeletons": skeletons,
		"karjon_done": st.npcQuests.get("karjon", false), "defeats": w.region.defeats,
		"objective": Region.hud_objective(st), "tracked": Region.tracked_quest(st, w.names),
		"opt_in": w.region.family_opt_in}


# ---------------------------------------------------------------- drawing

func _draw() -> void:
	var st: Dictionary = w.state
	var size_px := get_viewport_rect().size
	var off: Vector2 = size_px / 2.0 - Vector2(st.player.x, st.player.y)
	var font := ThemeDB.fallback_font
	if st.get("inCave", false):
		_draw_cave(off, font)
		_draw_simm(off)
		_draw_hud(size_px, font)
		return
	draw_rect(Rect2(Vector2.ZERO, size_px), COLOR_GRASS)
	draw_rect(Rect2(Vector2(45 * 32, 0) + off, Vector2(119 * 32, 25 * 32)), COLOR_SNOW)
	var rows := _sea_rows()
	for ty in rows.size():
		draw_rect(Rect2(Vector2(rows[ty] * 32, ty * 32) + off, Vector2((192 - rows[ty]) * 32, 32)), COLOR_SEA)
	_draw_inland_water(off, size_px, rows)
	# game.js:720 draws the cave mouth always and its KOOBAS label (and the map
	# marker, :594) only once caveDiscovered is set.
	var found: bool = st.get("caveDiscovered", false)
	for spot in [[Region.CAVE, "KOOBAS (cave mouth)" if found else "cave mouth, not found: no label", 58.0], [Region.VOLCANO, "VULKAAN (volcano)", 60.0]]:
		var mc: Vector2 = Vector2(spot[0].x, spot[0].y) + off
		draw_circle(mc, 14, Color("3a2f2a"))
		draw_arc(mc, spot[2], 0, TAU, 40, Color(1, 1, 1, 0.15), 1.0)
		draw_string(font, mc + Vector2(-40, -20), spot[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT if spot[0] != Region.CAVE or found else COLOR_DIM)
	if not found:
		draw_arc(Vector2(Region.CAVE.x, Region.CAVE.y) + off, 160, 0, TAU, 64, Color("8fd0ff", 0.35), 1.0)
		draw_string(font, Vector2(Region.CAVE.x - 60, Region.CAVE.y + 176) + off, "found within 160 px (game.js:506)", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
	for r in w.get("resources", []):
		if r.get("inCave", false):
			continue
		var rc := Vector2(r.x, r.y) + off
		draw_circle(rc, 9, Color("2e5a2a") if r.type == "wood" else Color("8a8a80"))
		draw_string(font, rc + Vector2(10, 4), r.type, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_DIM)
	for b in st.buildings:
		if b.type == "boat" and str(b.get("id", "boat:%d:%d" % [int(b.x), int(b.y)])) != str(st.get("boatId", "")):
			var bc := Vector2((b.x + 0.5) * 32, (b.y + 0.5) * 32) + off
			draw_rect(Rect2(bc - Vector2(20, 6), Vector2(40, 14)), Color("8a5a32"))
			draw_arc(bc, 42, 0, TAU, 32, Color(1, 1, 1, 0.15), 1.0)
			draw_string(font, bc + Vector2(-20, -12), "boat", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	draw_circle(Vector2(992, 928) + off, 26, Color("b88a4a"))
	draw_string(font, Vector2(992, 928) + off + Vector2(-20, -32), "LAAGER", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	for n in Region.NPCS:
		var c := Vector2(n.x, n.y) + off
		draw_rect(Rect2(c - Vector2(9, 14), Vector2(18, 28)), Color("c9a46a"))
		var done: bool = st.npcQuests.get(n.id, false)
		draw_string(font, c + Vector2(-24, -22), n.name + (" (done)" if done else ""), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
		draw_arc(c, Region.Policy.RANGE.npc, 0, TAU, 32, Color(1, 1, 1, 0.15), 1.0)
	var whale := Vector2(Region.WHALE.x, Region.WHALE.y) + off
	draw_circle(whale, 30, Color("8cb8cb"))
	draw_arc(whale, Region.Policy.WHALE_RANGE, 0, TAU, 64, Color(1, 1, 1, 0.12), 1.0)
	for a in w.animals:
		if Rules.HOSTILE_TYPES.has(a.type):
			draw_arc(Vector2(a.homeX, a.homeY) + off, 210 if a.type in ["skeleton", "troll"] else 150, 0, TAU, 48, Color(1, 1, 1, 0.10), 1.0)
	for d in st.drops:
		if not d.get("inCave", false):
			draw_rect(Rect2(Vector2(d.x - 5, d.y - 5) + off, Vector2(10, 10)), Color("e8d36a"))
			draw_string(font, Vector2(d.x + 7, d.y + 4) + off, "%s %d" % [d.id, d.amount], HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	for a in w.animals:
		var look: Array = CREATURE_LOOK.get(a.type, [Color("aaaaaa"), 10.0])
		var c := Vector2(a.x, a.y) + off
		var boss: bool = a.get("placeholder", "") == "boss"
		draw_circle(c, look[1] * (2.0 if boss else 1.0), COLOR_PROPOSED if boss else look[0])
		if a.get("chasing", false):
			draw_arc(c, look[1] + 4, 0, TAU, 24, Color("e05a4a"), 2.0)
		if a.get("calmUntil", 0) > st.worldAge:
			draw_arc(c, look[1] + 7, 0, TAU, 24, Color("8fd0ff"), 2.0)
		var label: String = ("BOSS STAND-IN (PROPOSED, troll rules)" if boss else a.type) + " hp %s" % str(a.hp)
		var lp := c + Vector2(-look[1], -look[1] * (2.0 if boss else 1.0) - 6)
		draw_string_outline(font, lp, label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(0, 0, 0, 0.8))
		draw_string(font, lp, label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	var penguin = w.region.get("penguin", null)
	if penguin != null:
		var pc := Vector2(penguin.x, penguin.y) + off
		draw_circle(pc, 9, Color("222831"))
		draw_circle(pc + Vector2(0, 2), 5, Color("f5f5f5"))
		draw_string_outline(font, pc + Vector2(-60, -14), "PENGUIN (family idea, behaviour undefined)", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(0, 0, 0, 0.8))
		draw_string(font, pc + Vector2(-60, -14), "PENGUIN (family idea, behaviour undefined)", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_PROPOSED)
	_draw_rainbow(off, font)
	_draw_simm(off)
	_draw_hud(size_px, font)


## game.js:793 in plan view: seven half-ellipse bands whose right foot is the
## gold, from 360 px to its left, and a gold mark while it is unclaimed.
func _draw_rainbow(off: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	var r = st.get("rainbow", null)
	if r == null or r.until <= st.worldAge or st.get("inCave", false) or st.get("interior", null) != null:
		return
	var end := Vector2(r.x, r.y) + off
	var colors := ["ef7772", "efad66", "eed777", "9cce8b", "80bbdb", "9e9bd5", "c49bce"]
	for i in colors.size():
		var pts := PackedVector2Array()
		for k in 33:
			var a := PI + PI * k / 32.0
			pts.append(Vector2(end.x - 180 + cos(a) * 180, end.y + sin(a) * (100 - i * 3)))
		draw_polyline(pts, Color(colors[i], 0.55), 3.0)
	if not r.claimed:
		draw_circle(end, 7, Color("ffe39a"))
		var label := "rainbow end \u00b7 %d s left" % int(ceilf(r.until - st.worldAge))
		draw_string_outline(font, end + Vector2(10, -8), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 4, Color(0, 0, 0, 0.8))
		draw_string(font, end + Vector2(10, -8), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)


var _rows_for = null
var _rows: Array = []


## The first sea tile on each row: 164 on the flat arena, the 0.6 coast on the
## 0.6 terrain.
func _sea_rows() -> Array:
	if _rows_for == w.terrain:
		return _rows
	_rows_for = w.terrain
	_rows = []
	for ty in 144:
		var tx := 0
		while tx < 192 and not (w.terrain.water((tx + 0.5) * 32, (ty + 0.5) * 32) and w.terrain.biome_at((tx + 0.5) * 32, (ty + 0.5) * 32) == "sea"):
			tx += 1
		_rows.append(tx)
	return _rows


## The camp lake, the second lake and the desert pond: inWater tiles west of
## the sea edge, only on the 0.6 terrain and only those in view.
func _draw_inland_water(off: Vector2, size_px: Vector2, rows: Array) -> void:
	if not (w.terrain is RealTerrain):
		return
	var x0 := maxi(0, floori(-off.x / 32))
	var y0 := maxi(0, floori(-off.y / 32))
	for ty in range(y0, mini(144, y0 + int(size_px.y / 32) + 2)):
		for tx in range(x0, mini(rows[ty], x0 + int(size_px.x / 32) + 2)):
			if w.terrain.water((tx + 0.5) * 32, (ty + 0.5) * 32):
				draw_rect(Rect2(Vector2(tx * 32, ty * 32) + off, Vector2(32, 32)), COLOR_SEA)


## The cave hall (model.js:243-244) with the arch of light at the exit.
func _draw_cave(off: Vector2, font: Font) -> void:
	draw_rect(Rect2(Vector2.ZERO, get_viewport_rect().size), Color("15110f"))
	for r in RealTerrain.DUNGEON_ROOMS + RealTerrain.DUNGEON_CORRIDORS:
		draw_rect(Rect2(Vector2(r[0] * 32, r[1] * 32) + off, Vector2(r[2] * 32, r[3] * 32)), Color("4a3f36"))
	var ex := Vector2(Region.DUNGEON_SPAWN.x, Region.DUNGEON_SPAWN.y) + off
	draw_arc(ex, 18, PI, TAU, 24, Color("ffe39a"), 4.0)
	draw_arc(ex, 48, 0, TAU, 48, Color(1, 1, 1, 0.15), 1.0)
	draw_string(font, ex + Vector2(-50, 30), "exit (arch of light)", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)
	draw_string(font, Vector2(12, 120), "IN THE %s CAVE HALL" % ("VOLCANO" if w.state.get("caveKind", "") == "volcano" else "FOREST"), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)


func _draw_simm(off: Vector2) -> void:
	var st: Dictionary = w.state
	var c := Vector2(st.player.x, st.player.y) + off
	if st.get("boatId", null) != null:
		draw_rect(Rect2(c - Vector2(20, 6), Vector2(40, 14)), Color("8a5a32"))
	var body := Color("f3c98b")
	if w.invulnerable > 0 and int(w.elapsed * 10) % 2 == 0:
		body = Color("fff3dd")
	draw_circle(c, 11, body)
	draw_line(c, c + Vector2(w.aim.x, w.aim.y) * 30, Color("ffffff"), 2.0)
	if w.fishing != null:
		# game.js:862: a line from above Simm to the float, and the float.
		var f := Vector2(w.fishing.x, w.fishing.y) + off
		draw_line(c + Vector2(0, -17), f, Color("f4dfa0"), 1.0)
		draw_circle(f, 3, Color("f7bb77"))
		draw_arc(Vector2(w.fishing.origin.x, w.fishing.origin.y) + off, Region.FISH_MOVE, 0, TAU, 24, Color(1, 1, 1, 0.25), 1.0)
		draw_string(ThemeDB.fallback_font, f + Vector2(-24, 22), "%.1f s of 3" % w.fishing.time, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, COLOR_TEXT)
	var t := Region.get_target(w) if not w.paused else {}
	if not t.is_empty():
		draw_string(ThemeDB.fallback_font, c + Vector2(-40, 30), "A: %s" % t.get("label", t.kind), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_TEXT)


func _draw_hud(size_px: Vector2, font: Font) -> void:
	var st: Dictionary = w.state
	var s := status()
	draw_rect(Rect2(0, 0, size_px.x, 96), Color(0, 0, 0, 0.55))
	draw_string(font, Vector2(12, 20), "GAME-006 REGION ENCOUNTER (BROWSER 0.6 RULES) \u00b7 DEMO \u00b7 %s %s" % [PRESET_KEYS[preset], Worlds.PRESETS[preset].name], HORIZONTAL_ALIGNMENT_LEFT, -1, 15, COLOR_TEXT)
	var hearts := ""
	for i in Rules.max_health(st):
		hearts += "#" if i < st.health else "-"
	draw_string(font, Vector2(12, 40), "Hearts %s \u00b7 XP %d (level %d) \u00b7 day %d %.0f s \u00b7 tool %s \u00b7 defeats %d \u00b7 skeleton health %s \u00b7 Karjon %s" % [
		hearts, st.xp, st.level, st.day, st.time, Rules.tool_id(w), s.defeats, str(s.skeletons), "done" if s.karjon_done else "open"],
		HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
	draw_string(font, Vector2(12, 60), "Objective: %s" % s.objective, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_TEXT)
	draw_string(font, Vector2(12, 80), "Tracker: %s \u00b7 %s" % [s.tracked.title, s.tracked.text], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_TEXT)
	var bag := []
	for k in ["bone", "ironOre", "frostShard", "wood", "pearl", "crystal", "trollMoss", "fish"]:
		if st.inventory.get(k, 0) > 0:
			bag.append("%s %d" % [k, st.inventory[k]])
	var pad = pad_state()
	var pad_text := "no pad" if pad == null else "pad buttons %s" % str(pad.buttons)
	draw_rect(Rect2(0, size_px.y - 128, size_px.x, 128), Color(0, 0, 0, 0.55))
	if log_lines.size() > 0:
		draw_rect(Rect2(size_px.x - 340, 100, 336, 10 + log_lines.size() * 17), Color(0, 0, 0, 0.45))
	draw_string(font, Vector2(12, size_px.y - 112), "Bag: %s (%d of 20 slots) \u00b7 bones on the ground %d \u00b7 whales released %d \u00b7 family placeholders %s \u00b7 pearl kept in the boat %s, %d waiting \u00b7 %s" % [
		", ".join(bag) if bag.size() > 0 else "empty", Rules.used_slots(st), s.ground_bones, st.get("whalesReleased", 0),
		"ON (opt-in, not 0.6)" if s.opt_in else "OFF (default)", "ON (opt-in, not 0.6)" if w.region.get("pearl_recovery", false) else "OFF (default)",
		int(st.get("pearlsInBoat", 0)), pad_text], HORIZONTAL_ALIGNMENT_LEFT, size_px.x - 24, 13, COLOR_TEXT)
	draw_string(font, Vector2(12, size_px.y - 92), DemoText.PRESET_NOTES[preset], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_PROPOSED if OPT_IN_PRESETS.has(preset) else COLOR_DIM)
	for i in DemoText.HELP.size():
		draw_string(font, Vector2(12, size_px.y - 66 + i * 20), DemoText.HELP[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
	for i in log_lines.size():
		draw_string(font, Vector2(size_px.x - 330, 116 + i * 17), str(log_lines[i]).left(48), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	if Rules.tool_id(w) == "rod" or w.fishing != null:
		# DEMO: the HUD line (Region.hud_prompt) only while the rod is in hand, so
		# the earlier presets look as before.
		var line := Region.hud_prompt(w)
		if line != "":
			draw_rect(Rect2(size_px.x / 2 - 220, size_px.y - 160, 440, 26), Color(0, 0, 0, 0.6))
			draw_string(font, Vector2(size_px.x / 2 - 210, size_px.y - 142), line, HORIZONTAL_ALIGNMENT_LEFT, 420, 14, COLOR_TEXT)
	if toast_left > 0 and toast != "":
		draw_rect(Rect2(size_px.x / 2 - 330, 104, 660, 46), Color(0, 0, 0, 0.6))
		draw_string(font, Vector2(size_px.x / 2 - 318, 124), toast, HORIZONTAL_ALIGNMENT_LEFT, 640, 15, COLOR_TEXT)
		draw_string(font, Vector2(size_px.x / 2 - 318, 142), toast_english(toast), HORIZONTAL_ALIGNMENT_LEFT, 640, 12, COLOR_DIM)
	if w.paused:
		_draw_menu(size_px, font)
	if w.death != null:
		draw_rect(Rect2(Vector2.ZERO, size_px), Color(0.05, 0.02, 0.08, 0.35 + 0.4 * minf(1.0, w.death.time)))
		draw_string(font, Vector2(size_px.x / 2 - 220, size_px.y / 2), "DEMO DEFEAT OVERLAY %.2f s of 2.7 s%s" % [w.death.time, " \u00b7 back at camp" if w.death.restored else ""], HORIZONTAL_ALIGNMENT_LEFT, -1, 18, COLOR_WARN)


func _draw_menu(size_px: Vector2, font: Font) -> void:
	var box := Rect2(size_px.x / 2 - 330, size_px.y / 2 - 140, 660, 250)
	draw_rect(box, Color(0.08, 0.07, 0.06, 0.92))
	var x := box.position.x + 18
	var y := box.position.y + 28
	if w.menu_kind == "npc":
		var d := Region.npc_dialog(w.state, w.npc_open, w.names)
		draw_string(font, Vector2(x, y), "%s \u00b7 %s" % [w.npc_open.name, w.npc_open.age], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_DIM)
		draw_string(font, Vector2(x, y + 26), d.headline, HORIZONTAL_ALIGNMENT_LEFT, 620, 15, COLOR_TEXT)
		draw_string(font, Vector2(x, y + 50), d.text, HORIZONTAL_ALIGNMENT_LEFT, 620, 14, COLOR_TEXT)
		var goods := []
		for g in d.goods:
			goods.append("%s %d/%d" % [g.name, g.have, g.need])
		var reward := []
		for r in d.reward:
			reward.append("%s x%d" % [r.name, r.amount])
		draw_string(font, Vector2(x, y + 80), "  ".join(goods), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
		if reward.size() > 0:
			draw_string(font, Vector2(x, y + 102), "TASU: " + "  ".join(reward), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
		var focused: bool = w.menu_buttons.has("quest")
		draw_rect(Rect2(x, y + 124, 300, 30), Color("6d8f4e") if d.button_enabled else Color("444444"))
		if focused:
			draw_rect(Rect2(x - 3, y + 121, 306, 36), Color("f1d793"), false, 2.0)
		draw_string(font, Vector2(x + 10, y + 144), d.button_label, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
		draw_string(font, Vector2(x, y + 190), "A / Enter: %s \u00b7 B / Esc: close" % ("press the button" if focused else "close (Close has focus)"), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, COLOR_DIM)
	elif w.menu_kind == "whale" and w.whale_game != null:
		var g: Dictionary = w.whale_game
		var title := Region.MSG_WHALE_HELLO if g.status == "ready" else (Region.MSG_WHALE_HOLD if g.status == "playing" else Region.MSG_WHALE_CAUGHT)
		draw_string(font, Vector2(x, y), title, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
		var track := Rect2(x, y + 40, 620, 22)
		draw_rect(track, Color("1d3a4c"))
		draw_rect(Rect2(x + (g.target - 0.2) * 620, y + 40, 0.4 * 620, 22), Color("d8b54a", 0.6))
		draw_rect(Rect2(x + g.marker * 620 - 3, y + 36, 6, 30), Color("ffffff"))
		draw_rect(Rect2(x, y + 76, 620 * g.progress, 10), Color("8fd0ff"))
		draw_string(font, Vector2(x, y + 110), "time %.1f s of %.0f \u00b7 progress %.2f \u00b7 held %s" % [g.time, Region.WHALE_ESCAPE_TIME, g.progress, str(w.whale_held)], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, COLOR_DIM)
		var hint := "A / Enter: throw the light harpoon" if g.status == "ready" else ("Hold RT / Space: the marker rises. Let go: it falls." if g.status == "playing" else Region.MSG_WHALE_RELEASE_HINT)
		draw_string(font, Vector2(x, y + 140), hint, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, COLOR_TEXT)
	else:
		draw_string(font, Vector2(x, y), "DEMO MENU STAND-IN: %s (Esc, pad B or Menu closes)" % str(w.menu_kind), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, COLOR_TEXT)
