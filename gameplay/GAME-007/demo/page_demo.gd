extends Node2D
## DEMO ONLY. GAME-007 placeholder page: the browser 0.6 title screen, the pause
## menu and its options, the HUD and its toasts, the input, the language and the
## focus marks, and one room of the home where Simm moves, drops an item and
## picks it up. Boxes and text stand in for every picture. The save and the
## settings live in memory only (`memory` stands in for localStorage); nothing
## is written to disk.
##
## The rules come from the GAME-007 modules, unchanged: title_rules.gd and
## save_rules.gd (the title, the save), options_rules.gd (the keys and the pad
## in each state, the pause menu, language, zoom, sound, fullscreen, help),
## hud_rules.gd (the HUD, the toast, the controller line), input_rules.gd
## (pointer, key up, blur, camera turn), i18n_rules.gd with 0.6's own table in
## fixtures/browser_i18n.json (English), a11y_rules.gd (the page language, the
## focus outline, the bag's labels) and play_rules.gd (the bag's Drop, the
## room's targets, A on a drop, the drop lifetime, the bed). The room's walls
## and solid furniture are fixtures/real_terrain.gd's copy of game.js:458. The
## menus' button boxes are 0.6's own, from fixtures/browser_options.json.
##
## Browser 0.6 input. Title: Enter or pad A starts; pad Y starts a new game, and
## asks first when a save is there; the mouse presses a button. Playing: WASD,
## the arrows or the left stick move; E or pad A uses the target; Esc or pad
## Menu pauses; I, C, K, J, pad View or d-pad up open the bag; 1 to 6 or LB / RB
## pick a tool; Z / V or d-pad left / right turn the camera (refused in a room);
## + / -, the wheel, or R3 held with the right stick zoom. Menus: the arrows,
## WASD, the d-pad or the left stick move; Enter, Space or pad A press; Esc, pad
## B or pad Menu close; [ / ] or LB / RB change the tab of a main menu. The mouse
## aims, focuses a menu button it moves over and presses the HUD and menu
## buttons.
##
## Demo only, not in 0.6: F1 to F4 load a page preset; F5 saves the page to
## memory as 0.6 does on pagehide; F9 reloads the page from memory; F6 moves the
## world age 600 seconds on; in the bag, up / down pick an item and Enter or pad
## A drops one (0.6 has a Drop button per item, game.js:66); Simm starts inside
## the home's first floor, and the way out does not lead outside.

const SaveRules := preload("res://save_rules.gd")
const TitleScreen := preload("res://title_rules.gd")
const Options := preload("res://options_rules.gd")
const HudRules := preload("res://hud_rules.gd")
const InputRules := preload("res://input_rules.gd")
const I18n := preload("res://i18n_rules.gd")
const A11y := preload("res://a11y_rules.gd")
const Play := preload("res://play_rules.gd")
const RealTerrain := preload("res://fixtures/real_terrain.gd")

const SAVES_PATH := "res://fixtures/browser_saves.json"
const TABLE_PATH := "res://fixtures/browser_i18n.json"
const OPTIONS_PATH := "res://fixtures/browser_options.json"

const ROOM_ID := "prefab-home"
const ROOM_ENTRY := {"x": 192.0, "y": 240.0}           # game.js:72, 6 * 32 and 7.5 * 32
const HOME_DOOR := {"x": 784.0, "y": 1112.0}           # the tenth slice's door point; the outside is not drawn
const ROOM_FURNITURE := [["bed", 3, 3], ["chest", 8, 3]]  # game.js:72
const ROOM_WELCOME := "Sinu kodu. Puhka voodis v\u00f5i sisusta tuba."   # game.js:72
const MORNING := "HEA HOMMIK!"                         # game.js:808
const NIGHT_FALLS := "\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind."  # game.js:508
const NEW_DAY := "Algab uus p\u00e4ev! Elasid \u00f6\u00f6 \u00fcle."         # game.js:508
const JUMP_PROMPT := "A / E \u00b7 H\u00fcppa"         # game.js:481
const PROMPT_PREFIX := "A / E \u00b7 "                 # game.js:481
const DAY_LENGTH := 360.0                              # model.js:82
const NIGHT_AT := 300.0                                # game.js:508
const HUNGER_RATE := 45.0 / 1000.0                     # model.js:82
## model.js:5, the names of the items the presets use; other ids show as they are.
const NAMES := {"wood": "Puit", "stone": "Kivi", "fiber": "Taimekiud", "berries": "Marjad", "cloth": "Kangas"}
const CANVAS := {"left": 0.0, "top": 0.0, "width": 1280.0, "height": 720.0}
const ROOM_CENTRE := Vector2(192.0, 160.0)
const MENU_KINDS_WITH_BOXES := ["pause", "language", "newgame"]

const KEY_CODES := {
	KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_ENTER: "Enter", KEY_KP_ENTER: "Enter", KEY_TAB: "Tab",
	KEY_1: "Digit1", KEY_2: "Digit2", KEY_3: "Digit3", KEY_4: "Digit4", KEY_5: "Digit5", KEY_6: "Digit6",
	KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD",
	KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft", KEY_RIGHT: "ArrowRight",
	KEY_E: "KeyE", KEY_R: "KeyR", KEY_C: "KeyC", KEY_K: "KeyK", KEY_I: "KeyI", KEY_J: "KeyJ",
	KEY_B: "KeyB", KEY_T: "KeyT", KEY_Z: "KeyZ", KEY_V: "KeyV", KEY_F: "KeyF", KEY_Q: "KeyQ",
	KEY_EQUAL: "Equal", KEY_MINUS: "Minus", KEY_KP_ADD: "NumpadAdd", KEY_KP_SUBTRACT: "NumpadSubtract",
	KEY_BRACKETLEFT: "BracketLeft", KEY_BRACKETRIGHT: "BracketRight", KEY_PAGEUP: "PageUp", KEY_PAGEDOWN: "PageDown",
}
## Godot's pad buttons to the browser's standard layout.
const PAD_BUTTONS := {
	JOY_BUTTON_A: 0, JOY_BUTTON_B: 1, JOY_BUTTON_X: 2, JOY_BUTTON_Y: 3,
	JOY_BUTTON_LEFT_SHOULDER: 4, JOY_BUTTON_RIGHT_SHOULDER: 5, JOY_BUTTON_BACK: 8, JOY_BUTTON_START: 9,
	JOY_BUTTON_LEFT_STICK: 10, JOY_BUTTON_RIGHT_STICK: 11,
	JOY_BUTTON_DPAD_UP: 12, JOY_BUTTON_DPAD_DOWN: 13, JOY_BUTTON_DPAD_LEFT: 14, JOY_BUTTON_DPAD_RIGHT: 15,
}
const TRIGGERS := {JOY_AXIS_TRIGGER_LEFT: 6, JOY_AXIS_TRIGGER_RIGHT: 7}
const STICKS := {JOY_AXIS_LEFT_X: 0, JOY_AXIS_LEFT_Y: 1, JOY_AXIS_RIGHT_X: 2, JOY_AXIS_RIGHT_Y: 3}
## Demo only: the trigger counts as held past a quarter of its travel.
const TRIGGER_DOWN := 0.25

## Demo only: the shortcut keys and what each does.
const DEMO_KEYS := {
	KEY_F1: "preset 1: a fresh page with no save",
	KEY_F2: "preset 2: a saved game in memory (checkpoint_v6 of fixtures/browser_saves.json)",
	KEY_F3: "preset 3: the art does not load",
	KEY_F4: "preset 4: the tenth slice's room, 19 of 20 slots and one berries drop",
	KEY_F5: "save the page to memory, as 0.6 does on pagehide",
	KEY_F6: "move the world age 600 seconds on",
	KEY_F9: "reload the page from memory",
}
const PRESETS := [KEY_F1, KEY_F2, KEY_F3, KEY_F4]

const COLOR_BG := Color("17241c")
const COLOR_PANEL := Color("24352b")
const COLOR_FLOOR := Color("6b5236")
const COLOR_WALL := Color("3b2c1d")
const COLOR_TEXT := Color("f2efe4")
const COLOR_DIM := Color("a9b3a4")
const COLOR_BUTTON := Color("35503f")
const COLOR_OFF := Color("2b3530")
const COLOR_WARN := Color("f0a868")
const COLOR_TARGET := Color("f7d678")
const ITEM_COLORS := {"wood": Color("b07a43"), "stone": Color("9aa0a6"), "fiber": Color("9fc36a"), "berries": Color("c0405a"), "cloth": Color("d9cfb8")}

var saves: Dictionary
var table
var terrain
var browser_rects := {}

var preset := 0
var memory := {}
var art_ok := true
var title
var opts
var hud
var st: Dictionary = {}
var tool := 0
var aim := {"x": 1.0, "y": 0.0}
var face := 1
var pointer = null
var pad_aimed := false
var pad_move := Vector2.ZERO
var target = null
var lock = null
var bag_index := 0
var bag_feedback := ""
var demo_note := ""
var now_ms := 0.0
var auto_frames := true
var pad_on := false
var pad_buttons := {}
var pad_axes := [0.0, 0.0, 0.0, 0.0]
var log_lines: Array = []
var last_events: Array = []
var saves_written := 0
var page_loads := 0
## How many draws ran to their end, in all and per screen (tests/run_demo_frames.gd).
var draws := 0
var drawn_screens := {}


func _ready() -> void:
	setup()
	if Input.get_connected_joypads().size() > 0:
		pad_on = true
	Input.joy_connection_changed.connect(func(_d: int, connected: bool) -> void: pad_on = connected or Input.get_connected_joypads().size() > 0)


## Reads the fixtures and loads the first preset. Tests call this.
func setup() -> void:
	if terrain != null:
		return
	saves = _json(SAVES_PATH)
	table = I18n.Table.new(_json(TABLE_PATH).get("table", []))
	terrain = RealTerrain.new()
	var moves: Dictionary = _json(OPTIONS_PATH).get("moves", {})
	for kind in MENU_KINDS_WITH_BOXES:
		browser_rects[kind] = moves[kind].rects
	load_preset(0)


static func _json(path: String) -> Dictionary:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


func _process(delta: float) -> void:
	if auto_frames:
		tick(minf(delta, 0.05))


# ---------- The page ----------

func load_preset(i: int) -> void:
	if terrain == null:
		setup()
	preset = i
	memory = {}
	art_ok = i != 2
	if i == 1:
		for c in saves.load_cases:
			if c.id == "checkpoint_v6":
				memory["simm-save-v1"] = c.raw
	elif i == 3:
		memory["simm-save-v1"] = room_save()
	load_page()
	_note("demo: " + DEMO_KEYS[PRESETS[i]])


## The tenth slice's prepared room (room_route.json, run room_en): 340 fiber, 3
## wood and 1 stone (19 of 20 slots), world age 5000, time 10, day 4, and 1
## berries on the first floor at (96, 176) that expires at 5008. Simm stands at
## the room's entry point.
func room_save() -> String:
	var s: Dictionary = saves.fresh_state.duplicate(true)
	s["player"] = {"x": ROOM_ENTRY.x, "y": ROOM_ENTRY.y, "face": 1, "walk": 0}
	s.inventory["fiber"] = 340
	s.inventory["wood"] = 3
	s.inventory["stone"] = 1
	s["worldAge"] = 5000
	s["time"] = 10
	s["day"] = 4
	s["interior"] = {"id": ROOM_ID, "level": 0, "outside": HOME_DOOR.duplicate()}
	s["roomItems"] = _furniture()
	s["drops"] = [{"id": "berries", "amount": 1, "x": 96, "y": 176, "inCave": false, "caveKind": "forest", "room": ROOM_ID, "level": 0, "expires": 5008}]
	return SaveRules.save_text(s, [])


static func _furniture() -> Array:
	var out := []
	for f in ROOM_FURNITURE:
		var b := {"type": f[0], "x": f[1], "y": f[2], "room": ROOM_ID, "level": 0}
		if f[0] == "chest":
			b["items"] = {}
		out.append(b)
	return out


## One page load from what `memory` holds. The art loads at once unless the
## preset says it fails.
func load_page() -> void:
	page_loads += 1
	var stored := {}
	for k in ["simm-language", "simm-zoom"]:
		if memory.has(k):
			stored[k] = memory[k]
	stored["simm-save-v1"] = memory.has("simm-save-v1")
	opts = Options.new(stored)
	opts.menu_rects = browser_rects.duplicate(true)
	opts.assets_ready = art_ok
	title = TitleScreen.new(memory.get("simm-save-v1"), opts.lang, saves.fresh_state, saves.start_player, SaveRules.start_animals([]), terrain)
	hud = HudRules.Hud.new()
	st = {}
	tool = 0
	aim = {"x": 1.0, "y": 0.0}
	face = 1
	pointer = null
	target = null
	lock = null
	bag_index = 0
	bag_feedback = ""
	demo_note = ""
	if art_ok:
		title.art_loaded()
	else:
		title.art_failed()
	_drain()
	queue_redraw()


func phase() -> String:
	if title.script_stopped:
		return "stopped"
	return "play" if title.started else "title"


func tr_text(s: String) -> String:
	return table.tr_text(s, opts.lang)


func _note(line: String) -> void:
	log_lines.append(line)
	while log_lines.size() > 6:
		log_lines.pop_front()


# ---------- Frames ----------

## One browser frame (game.js:882): the pad first, then the update while the
## game runs. Tests call this.
func tick(dt: float) -> void:
	now_ms += dt * 1000.0
	_read_pad()
	_drain()
	if phase() == "play" and not opts.paused and opts.assets_ready:
		_update(dt)
	_drain()
	queue_redraw()


func held_buttons() -> Array:
	var down := []
	for b in pad_buttons:
		if pad_buttons[b]:
			down.append(b)
	down.sort()
	return down


func _read_pad() -> void:
	hud.controller(pad_on, opts.lang)
	if not pad_on:
		pad_move = Vector2.ZERO
		return
	var down := held_buttons()
	if phase() == "title" or title.paused:
		title.pad_frame(down)
		# One pad history for the page, as in 0.6.
		opts.pad_previous = {}
		for i in down:
			opts.pad_previous[int(i)] = true
		opts.pad_read_at = now_ms
		_after_title()
		return
	if phase() != "play":
		return
	var r: Dictionary = opts.pad_frame(down, pad_axes, now_ms)
	pad_move = Vector2(float(r.get("x", 0.0)), float(r.get("y", 0.0)))
	pad_aimed = bool(r.get("aimed", false))
	# game.js:573-574, the page's own part: the right stick aims (no camera
	# turn here, since isOutside() is false in this page), turns Simm past 0.15
	# to a side and lets go of the pointer; the left stick also lets go of it.
	if pad_aimed and not opts.paused and opts.build_type == null:
		var n := Options.js_hypot(float(pad_axes[2]), float(pad_axes[3]))
		var v: Array = InputRules.rotate_vector(float(pad_axes[2]) / n, float(pad_axes[3]) / n, 0)
		aim = {"x": v[0], "y": v[1]}
		if absf(float(v[0])) > 0.15:
			face = -1 if float(v[0]) < 0.0 else 1
		pointer = null
	if absf(float(pad_axes[0])) > Options.MOVE_STICK or absf(float(pad_axes[1])) > Options.MOVE_STICK:
		pointer = null


## game.js:495-508, the parts this page has: the toast and counters, the clock,
## the drops' lifetime, the effects and the walk.
func _update(dt: float) -> void:
	hud.frame(dt)
	var was_night := float(st.time) >= NIGHT_AT
	st["worldAge"] = float(st.get("worldAge", 0.0)) + dt
	st["time"] = float(st.time) + dt
	while float(st.time) >= DAY_LENGTH:
		st["time"] = float(st.time) - DAY_LENGTH
		st["day"] = int(st.day) + 1
	st["hunger"] = maxf(0.0, float(st.hunger) - dt * HUNGER_RATE)
	st["drops"] = Play.keep_drops(st.get("drops", []), float(st.worldAge))
	if not was_night and float(st.time) >= NIGHT_AT:
		hud.notify(tr_text(NIGHT_FALLS))
	if was_night and float(st.time) < NIGHT_AT:
		hud.notify(tr_text(NEW_DAY))
	st["effects"] = Play.tick_effects(st.get("effects", {}), dt)
	_walk(dt)
	_choose_target()


func _key(code: String) -> bool:
	return bool(opts.keys.get(code, false))


func _walk(dt: float) -> void:
	var dx := (1.0 if _key("KeyD") or _key("ArrowRight") else 0.0) - (1.0 if _key("KeyA") or _key("ArrowLeft") else 0.0) + pad_move.x
	var dy := (1.0 if _key("KeyS") or _key("ArrowDown") else 0.0) - (1.0 if _key("KeyW") or _key("ArrowUp") else 0.0) + pad_move.y
	var n := Options.js_hypot(dx, dy)
	if n <= 0.0:
		st.player["walk"] = 0
		return
	if n > 1.0:
		dx /= n
		dy /= n
	var speed := Play.move_speed(false, float(st.get("effects", {}).get("speed", 0.0)))
	var p: Dictionary = st.player
	var nx := float(p.x) + dx * speed * dt
	var ny := float(p.y) + dy * speed * dt
	if not blocked(nx, float(p.y)):
		p["x"] = nx
	if not blocked(float(p.x), ny):
		p["y"] = ny
	if dx != 0.0:
		face = -1 if dx < 0.0 else 1
	if pointer == null and not pad_aimed:
		var length := Options.js_hypot(dx, dy)
		aim = {"x": dx / length, "y": dy / length}


func blocked(x: float, y: float) -> bool:
	return terrain.blocked({"state": st}, x, y, false, false)


func _room() -> Dictionary:
	var inter = st.get("interior")
	return inter if inter is Dictionary else {}


func _choose_target() -> void:
	var inter := _room()
	if inter.is_empty():
		target = null
		lock = null
		return
	var cands := Play.room_candidates(st.player, st.get("drops", []), st.get("roomItems", []), str(inter.id), int(inter.get("level", 0)), NAMES)
	var r := Play.choose(cands, st.player, aim, lock)
	target = r.target
	lock = r.lock


func label_text(c: Dictionary) -> String:
	var out := ""
	for part in c.label:
		out += tr_text(str(part))
	return out


func prompt_text() -> String:
	return PROMPT_PREFIX + label_text(target) if target != null else tr_text(JUMP_PROMPT)


# ---------- What the modules ask the page to do ----------

func _drain() -> void:
	_sync_actions()
	var guard := 0
	while guard < 20:
		guard += 1
		var evs: Array = title.take_events()
		evs.append_array(opts.events)
		opts.events = []
		if evs.is_empty():
			break
		for e in evs:
			last_events.append(e)
			_handle(e)
	while last_events.size() > 40:
		last_events.pop_front()
	_sync_actions()


## Out of the bag, menu buttons work as options_rules.gd runs them.
func _sync_actions() -> void:
	if opts.menu_kind != "bag":
		opts.actions_run = true


func _handle(e: Array) -> void:
	match str(e[0]):
		"toast":
			hud.notify(str(e[1]))
		"interact":
			_interact()
		"selectTool":
			var r := HudRules.select_tool(st.tools, tool, int(e[1]))
			if r.refused:
				hud.notify(HudRules.TEXT[opts.lang]["craft_first"])
			else:
				tool = int(r.tool)
		"cycleTool":
			tool = HudRules.cycle_tool(st.tools, tool, int(e[1]))
		"rotateCamera":
			var r := InputRules.rotate_camera(st.get("camera", 0), bool(st.get("inCave", false)), not _room().is_empty(), int(e[1]), opts.lang)
			st["camera"] = r.camera
			for c in r.calls:
				if c[0] == "toast":
					hud.notify(str(c[1]))
			if r.calls.is_empty():
				_note("camera turn refused in a room (game.js:60)")
		"openModal":
			# The bag's own buttons are not in options_rules.gd; in the bag this
			# page takes A and Enter itself (demo only).
			opts.actions_run = str(e[1]) != "bag"
			if str(e[1]) == "bag":
				bag_index = clampi(bag_index, 0, maxi(0, bag_items().size() - 1))
				bag_feedback = ""
			if str(e[1]) == "pause":
				save_page()
		"moveMenu":
			if opts.menu_kind == "bag":
				var n := bag_items().size()
				if n > 0:
					bag_index = clampi(bag_index + int(e[2]) + int(e[1]), 0, n - 1)
		"activateMenu":
			if opts.menu_kind == "bag":
				drop_selected()
		"startNewGame":
			_new_game()
		"applyStaticLanguage":
			title.lang = opts.lang
			hud.language_changed()
			lock = null
			if opts.stored.has("simm-language"):
				memory["simm-language"] = opts.stored["simm-language"]
		"set_zoom":
			memory["simm-zoom"] = opts.stored["simm-zoom"]
		"updateHUD", "draw", "refresh", "start", "scroll", "modal", "openMain", "setVolume", "request_fullscreen", "exit_fullscreen":
			pass
		_:
			_note("not run in this demo: " + str(e))


func _after_title() -> void:
	_drain()
	if phase() == "play" and st.is_empty():
		_begin_play()


func _begin_play() -> void:
	opts.start()
	opts.save_found = title.save_found
	st = title.state
	if title.store != null:
		memory["simm-save-v1"] = title.store
	if _room().is_empty():
		_enter_room()
	_choose_target()
	_drain()


## enterHouse for the prefab home's first floor (game.js:72). Demo only: 0.6
## starts Simm outside; this page has no outside. Its toast is not shown, so the
## title's toast stays on.
func _enter_room() -> void:
	var items: Array = st.get("roomItems", [])
	if not items.any(func(b): return b.get("room") == ROOM_ID):
		items.append_array(_furniture())
	st["roomItems"] = items
	st["interior"] = {"id": ROOM_ID, "level": 0, "outside": HOME_DOOR.duplicate()}
	st.player["x"] = ROOM_ENTRY.x
	st.player["y"] = ROOM_ENTRY.y
	st["shelterFound"] = true
	pointer = null
	_note("demo: Simm starts in the home (0.6 toast: " + tr_text(ROOM_WELCOME) + ")")


func _new_game() -> void:
	opts.close_modal()
	title.start_new_game()
	st = title.state
	memory["simm-save-v1"] = title.store
	tool = 0
	lock = null
	target = null
	_enter_room()
	_choose_target()


func _interact() -> void:
	if target == null:
		_note("A with no target jumps in 0.6; not in this demo")
		return
	match str(target.kind):
		"drop":
			var r := Play.pick_up(st.inventory, int(st.bagSlots), st.drops, int(target.ref))
			if r.ok:
				st["inventory"] = r.inventory
				st["drops"] = r.drops
			hud.notify(tr_text(r.toast))
		"bed":
			var r := Play.sleep(float(st.worldAge), float(st.time), int(st.day))
			st["worldAge"] = r.world_age
			st["time"] = r.time
			st["day"] = r.day
			st["nightsSurvived"] = int(st.get("nightsSurvived", 0)) + 1
			st["health"] = max_health()
			st["hunger"] = maxf(25.0, float(st.hunger))
			st["thirst"] = maxf(50.0, float(st.get("thirst", 100)))
			save_page()
			hud.notify(tr_text(MORNING))
		"chest":
			opts.open_modal("chest")
		_:
			demo_note = "demo: the way out leads outside in 0.6; this page has no outside"
			_note(demo_note)


func max_health() -> int:
	return HudRules.max_health(int(st.get("skills", {}).get("combat", 0)), false, false)


func bag_items() -> Array:
	var out := []
	if st.is_empty():
		return out
	for k in st.inventory:
		if int(st.inventory[k]) > 0:
			out.append(k)
	return out


## The bag's Drop for the chosen item (game.js:66, model.js:86).
func drop_selected() -> void:
	var items := bag_items()
	if items.is_empty():
		return
	bag_index = clampi(bag_index, 0, items.size() - 1)
	var inter := _room()
	var r := Play.drop_item(st.inventory, str(items[bag_index]), st.player, aim, float(st.worldAge),
		inter.get("id") if not inter.is_empty() else null, int(inter.get("level", 0)), bool(st.get("inCave", false)), st.get("caveKind"))
	if not r.ok:
		return
	st["inventory"] = r.inventory
	var drops: Array = st.get("drops", [])
	drops.append(r.drop)
	st["drops"] = drops
	bag_feedback = tr_text(Play.DROPPED)
	bag_index = clampi(bag_index, 0, maxi(0, bag_items().size() - 1))


## pagehide, blur and the pause menu save (game.js:535, :290).
func save_page() -> void:
	if phase() != "play":
		return
	memory["simm-save-v1"] = SaveRules.save_text(st, title.animals)
	saves_written += 1


# ---------- Input ----------

func _input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Every input goes through here. Tests call this.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventKey:
		return _on_key(ev)
	if ev is InputEventJoypadButton:
		if PAD_BUTTONS.has(ev.button_index):
			pad_on = true
			pad_buttons[PAD_BUTTONS[ev.button_index]] = ev.pressed
			return true
		return false
	if ev is InputEventJoypadMotion:
		pad_on = true
		if STICKS.has(ev.axis):
			pad_axes[STICKS[ev.axis]] = ev.axis_value
			return true
		if TRIGGERS.has(ev.axis):
			pad_buttons[TRIGGERS[ev.axis]] = ev.axis_value > TRIGGER_DOWN
			return true
		return false
	if ev is InputEventMouseMotion:
		pointer_moved(ev.position, ev.relative)
		return true
	if ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_LEFT:
			if ev.pressed:
				pointer_pressed(ev.position)
			else:
				for c in InputRules.pointer_up():
					_note("pointer up: " + str(c[0]) + " (not run in this demo)")
			return true
		if ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			if phase() == "play":
				opts.wheel(-100.0 if ev.button_index == MOUSE_BUTTON_WHEEL_UP else 100.0)
				_drain()
			return true
	return false


func _on_key(ev: InputEventKey) -> bool:
	if DEMO_KEYS.has(ev.keycode):
		if ev.pressed and not ev.echo:
			demo_key(ev.keycode)
		return true
	var code: String = KEY_CODES.get(ev.keycode, "")
	if code == "":
		return false
	if ev.pressed:
		if phase() == "title" or title.paused:
			if not ev.echo:
				title.key(code)
			_after_title()
		elif phase() == "play":
			opts.key(code, ev.echo, ev.ctrl_pressed or ev.alt_pressed or ev.meta_pressed)
	elif phase() == "play":
		var r := InputRules.key_up(opts.keys, code)
		opts.keys = r.keys
		for c in r.calls:
			_note("key up: " + str(c[0]) + " (not run in this demo)")
	_drain()
	return true


func demo_key(k: int) -> void:
	if k in PRESETS:
		load_preset(PRESETS.find(k))
	elif k == KEY_F5:
		save_page()
		_note("demo: saved to memory")
	elif k == KEY_F6:
		if phase() == "play":
			st["worldAge"] = float(st.worldAge) + 600.0
			_note("demo: world age +600 s")
	elif k == KEY_F9:
		save_page()
		load_page()
		_note("demo: reloaded from memory")
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and opts != null:
		blur()
	elif what == NOTIFICATION_WM_CLOSE_REQUEST and opts != null:
		save_page()


## Blur (game.js:535): the keys are let go and the game saves.
func blur() -> void:
	var r := InputRules.blur()
	opts.keys = r.keys
	for c in r.calls:
		if c[0] == "save":
			save_page()


func view_box() -> Dictionary:
	return Options.view_size(CANVAS.width, CANVAS.height, opts.zoom)


func camera_corner() -> Vector2:
	var v := view_box()
	return ROOM_CENTRE - Vector2(float(v.width), float(v.height)) / 2.0


func to_screen(x: float, y: float) -> Vector2:
	return (Vector2(x, y) - camera_corner()) * float(view_box().zoom)


func pointer_moved(pos: Vector2, rel: Vector2) -> void:
	if menu_open():
		var hit := button_at(pos)
		if hit >= 0:
			var b: Array = buttons()[hit]
			if title.paused:
				var i: int = title.menu_buttons.find(b[0])
				if i >= 0 and InputRules.menu_pointer_move(i, title.menu_index, rel.x, rel.y) >= 0:
					title.menu_index = i
					title.focus = b[0]
			else:
				var i: int = opts.menu_buttons.find(b[0])
				if i >= 0 and InputRules.menu_pointer_move(i, opts.menu_index, rel.x, rel.y) >= 0:
					opts.menu_index = i
					opts.focus = b[0]
		return
	if phase() != "play":
		return
	var v := view_box()
	var c := camera_corner()
	var world := InputRules.pointer_world(pos.x, pos.y, CANVAS, float(v.width), float(v.height), c.x, c.y, st.get("camera", 0), false, func(_x, _y): return 0)
	var r := InputRules.pointer_move(rel.x, rel.y, world, float(st.player.x), float(st.player.y), face)
	if r.is_empty():
		return
	aim = {"x": r.aim[0], "y": r.aim[1]}
	face = r.face
	pointer = r.pointer
	opts.input_mode = r.input_mode


func pointer_pressed(pos: Vector2) -> void:
	var hit := button_at(pos)
	if hit >= 0:
		press(buttons()[hit][0])
		return
	if phase() == "play":
		var r := InputRules.pointer_down(true, opts.paused, opts.death, opts.build_type != null, 1, [0.0, 0.0])
		for c in r.calls:
			if c[0] == "beginAction":
				_note("pointer down: beginAction (not run in this demo)")
		if r.has("input_mode"):
			opts.input_mode = r.input_mode


## A click on a button the page shows.
func press(id: String) -> void:
	if phase() == "title" and not title.paused:
		match id:
			"lang_en":
				opts.click(".language-choices [data-language=\"en\"]")
			"lang_et":
				opts.click(".language-choices [data-language=\"et\"]")
			_:
				title.focus = id
				title.click(id)
		_after_title()
		return
	if title.paused:
		title.click(id)
		_after_title()
		return
	match id:
		"closeModal":
			opts.click("#closeModal")
		"zoomOut", "zoomIn", "audioButton", "fullscreenButton", "helpButton", "languageButton", "pauseButton":
			opts.click("#" + id)
		_:
			if opts.menu_kind != "" and id in opts.menu_buttons:
				opts.press_button(id)
	_drain()


func menu_open() -> bool:
	return title.paused or (phase() == "play" and opts.paused)


# ---------- Layout ----------

const HUD_BUTTONS := [["zoomOut", 818, 36], ["zoomIn", 918, 36], ["audioButton", 962, 150], ["fullscreenButton", 1118, 150],
	["helpButton", 818, 100], ["languageButton", 924, 110], ["pauseButton", 1040, 110]]
const PANEL := Rect2(100, 50, 1080, 600)


## The buttons on screen now: [id, Rect2, label].
func buttons() -> Array:
	var out := []
	if phase() == "title" and not title.paused:
		var T: Dictionary = TitleScreen.TEXT[opts.lang]
		out.append(["startButton", Rect2(440, 400, 400, 56), title_texts().start])
		out.append(["newGameButton", Rect2(440, 468, 400, 44), T["new_game"]])
		out.append(["lang_en", Rect2(440, 524, 196, 36), "English"])
		out.append(["lang_et", Rect2(644, 524, 196, 36), "Eesti"])
		return out
	if title.paused:
		var rects: Array = browser_rects["newgame"]
		var boxes := _fit(rects)
		for i in title.menu_buttons.size():
			out.append([title.menu_buttons[i], boxes[i], TitleScreen.TEXT[opts.lang][title.menu_buttons[i]]])
		return out
	if phase() != "play":
		return out
	if opts.paused:
		out.append(["closeModal", Rect2(PANEL.end.x - 44, PANEL.position.y + 8, 36, 32), "\u00d7"])
		var m = opts.view().modal
		if opts.menu_kind in MENU_KINDS_WITH_BOXES and m != null:
			var boxes := _fit(browser_rects[opts.menu_kind])
			for i in m.buttons.size():
				out.append([m.buttons[i][0], boxes[i], m.buttons[i][1]])
		return out
	var hv: Dictionary = opts.view().hud
	var labels := {"zoomOut": hv.zoomOut, "zoomIn": hv.zoomIn, "audioButton": hv.audioButton, "fullscreenButton": hv.fullscreenButton,
		"helpButton": hv.helpButton, "languageButton": hv.languageButton, "pauseButton": hv.pauseButton}
	for i in HUD_BUTTONS.size():
		var b: Array = HUD_BUTTONS[i]
		out.append([b[0], Rect2(b[1], 12 if i < 4 else 52, b[2], 32), labels[b[0]]])
	return out


## 0.6's own button boxes for a menu, scaled into the demo's panel. Only the
## drawing is scaled; the moves use 0.6's boxes as they are.
func _fit(rects: Array) -> Array:
	var x0 := INF
	var y0 := INF
	var x1 := -INF
	var y1 := -INF
	for r in rects:
		x0 = minf(x0, r[0])
		y0 = minf(y0, r[1])
		x1 = maxf(x1, r[0] + r[2])
		y1 = maxf(y1, r[1] + r[3])
	var s := minf(1.0, minf(980.0 / (x1 - x0), 360.0 / (y1 - y0)))
	var out := []
	for r in rects:
		out.append(Rect2(150 + (r[0] - x0) * s, 150 + (r[1] - y0) * s, r[2] * s, r[3] * s))
	return out


func button_at(pos: Vector2) -> int:
	var bs := buttons()
	for i in bs.size():
		if (bs[i][1] as Rect2).has_point(pos):
			return i
	return -1


func title_texts() -> Dictionary:
	var T: Dictionary = TitleScreen.TEXT[opts.lang]
	return {
		"start": T["continue" if title.save_found else "start"],
		"intro": T["intro_found" if title.save_found else "intro"],
		"new_game": T["new_game"],
		"load_status": T["ready"] if title.assets_ready else (T["art_failed"] if not art_ok else T["load_status"]),
		"disabled": title.start_disabled,
	}


func hud_state() -> Dictionary:
	var e: Dictionary = st.get("effects", {})
	return {"health": float(st.health), "max_health": max_health(), "hunger": float(st.hunger), "time": float(st.time), "day": int(st.day),
		"speed": float(e.get("speed", 0.0)), "peace": float(e.get("peace", 0.0)), "outside": _room().is_empty(), "biome": "forest",
		"world_age": float(st.get("worldAge", 0.0)), "heat": float(st.get("heat", 0.0)), "thirst": float(st.get("thirst", 100.0)),
		"invulnerable": hud.invulnerable, "damage_flash": hud.damage_flash, "paused": false, "down": false}


## The outline 0.6's style sheet gives a menu button: focused, or only marked
## by the pad (a11y_rules.gd).
func outline_of(id: String) -> Array:
	if phase() != "play" or not opts.paused:
		return []
	if opts.focus == id:
		return A11y.outline(true, false)
	var mv = opts.view().pad_focused
	if mv == id:
		return A11y.outline(false, false)
	return []


## What the page shows, for the tests and the README.
func view() -> Dictionary:
	var v := {"phase": phase(), "preset": preset, "lang": opts.lang, "page_lang": A11y.page_lang(opts.lang, true),
		"memory_keys": memory.keys(), "saves_written": saves_written, "page_loads": page_loads, "buttons": [], "title": title_texts(),
		"question": title.paused, "toast": {"text": hud.toast_text, "hidden": hud.toast_hidden, "time": hud.toast_time},
		"controller": hud.controller_text, "menu": opts.menu_kind if opts.menu_kind != "" else null, "focus": opts.focus}
	for b in buttons():
		v.buttons.append([b[0], b[2]])
	if phase() == "play":
		v["hud"] = HudRules.hud(hud_state(), opts.lang)
		v["refresh"] = HudRules.refresh(st.tools, tool, st.inventory, int(st.bagSlots), int(st.get("points", 0)), int(st.get("level", 1)), null, opts.lang)
		v["prompt"] = prompt_text()
		v["prompt_hidden"] = opts.paused
		v["target"] = {"kind": target.kind, "ref": target.get("ref"), "label": label_text(target)} if target != null else null
		v["player"] = [float(st.player.x), float(st.player.y)]
		v["aim"] = [float(aim.x), float(aim.y)]
		v["inventory"] = st.inventory.duplicate()
		v["drops"] = st.get("drops", []).duplicate(true)
		v["bag"] = A11y.bag_labels(_bag_only(), _names_in_language())
		v["bag_feedback"] = bag_feedback
		v["zoom"] = opts.zoom
		v["modal"] = opts.view().modal
	return v


func _bag_only() -> Dictionary:
	var out := {}
	for k in bag_items():
		out[k] = st.inventory[k]
	return out


func _names_in_language() -> Dictionary:
	var out := {}
	for k in NAMES:
		out[k] = tr_text(NAMES[k])
	return out


# ---------- Drawing ----------

func _font() -> Font:
	return ThemeDB.fallback_font


func _text(pos: Vector2, s: String, size := 18, color := COLOR_TEXT, width := -1.0) -> void:
	draw_string(_font(), pos, s, HORIZONTAL_ALIGNMENT_LEFT, width, size, color)


func _draw() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), COLOR_BG)
	match phase():
		"stopped":
			_text(Vector2(80, 340), "0.6 stops at load here: the save's buildings value is not a list (game.js:119).", 20, COLOR_WARN)
		"title":
			_draw_title()
		"play":
			_draw_room()
			_draw_hud()
	if menu_open():
		_draw_menu()
	_draw_demo_strip()
	draws += 1
	drawn_screens[screen()] = int(drawn_screens.get(screen(), 0)) + 1


## The screen the page shows: stopped, title, question, play or menu:<kind>.
func screen() -> String:
	if title.paused:
		return "question"
	if phase() == "play" and opts.paused:
		return "menu:" + opts.menu_kind
	return phase()


func _draw_button(b: Array, enabled := true) -> void:
	var r: Rect2 = b[1]
	draw_rect(r, COLOR_BUTTON if enabled else COLOR_OFF)
	_text(r.position + Vector2(10, r.size.y / 2 + 6), str(b[2]), 16, COLOR_TEXT if enabled else COLOR_DIM, r.size.x - 14)
	var o := outline_of(b[0])
	if not o.is_empty():
		var width := float(str(o[1]).replace("px", ""))
		var offset := float(str(o[3]).replace("px", ""))
		draw_rect(r.grow(offset + width / 2.0), _rgb(str(o[2])), false, width)


static func _rgb(css: String) -> Color:
	var parts := css.replace("rgb(", "").replace(")", "").split(",")
	return Color8(int(parts[0]), int(parts[1]), int(parts[2]))


func _draw_title() -> void:
	var t := title_texts()
	_text(Vector2(440, 200), "Simm", 48)
	_text(Vector2(440, 250), "GAME-007 demo page: boxes and text only", 16, COLOR_DIM)
	_text(Vector2(440, 300), str(t.intro), 16, COLOR_TEXT, 480)
	for b in buttons():
		var on: bool = not title.start_disabled if b[0] == "startButton" else (not title.new_disabled if b[0] == "newGameButton" else true)
		_draw_button(b, on)
	_text(Vector2(440, 600), str(t.load_status), 16, COLOR_WARN if not art_ok else COLOR_DIM, 600)


func _draw_room() -> void:
	var z := float(view_box().zoom)
	var a := to_screen(64, 64)
	draw_rect(Rect2(a, Vector2(256, 192) * z), COLOR_FLOOR)
	draw_rect(Rect2(a, Vector2(256, 192) * z), COLOR_WALL, false, 6.0)
	for b in st.get("roomItems", []):
		if not Play.in_room(b, str(_room().get("id", "")), int(_room().get("level", 0))):
			continue
		var box: Array = RealTerrain.building_bounds(b, st.roomItems)
		for rr in box:
			draw_rect(Rect2(to_screen(rr[0], rr[1]), Vector2(rr[2], rr[3]) * z), Color("8a6d9e") if b.type == "bed" else Color("a8743a"))
		var c := to_screen((float(b.x) + 0.5) * 32, (float(b.y) + 0.5) * 32)
		_text(c + Vector2(-16, 4), str(b.type), 14)
	var ex := to_screen(Play.ROOM_EXIT.x, Play.ROOM_EXIT.y)
	draw_rect(Rect2(ex - Vector2(16, 4) * z, Vector2(32, 8) * z), Color("2e2015"))
	var inter := _room()
	for d in st.get("drops", []):
		if not Play.drawn(d, bool(st.get("inCave", false)), st.get("caveKind"), inter.get("id"), int(inter.get("level", 0))):
			continue
		var p := to_screen(float(d.x), float(d.y))
		draw_rect(Rect2(p - Vector2(5, 5) * z, Vector2(10, 10) * z), ITEM_COLORS.get(d.id, Color.WHITE))
	if target != null:
		draw_arc(to_screen(float(target.x), float(target.y)), 14 * z, 0, TAU, 32, COLOR_TARGET, 2.0)
	var me := to_screen(float(st.player.x), float(st.player.y))
	draw_circle(me, 9 * z, Color("e8c39e"))
	draw_line(me, me + Vector2(float(aim.x), float(aim.y)) * 20 * z, COLOR_TARGET, 2.0)


func _draw_hud() -> void:
	var h := HudRules.hud(hud_state(), opts.lang)
	var r := HudRules.refresh(st.tools, tool, st.inventory, int(st.bagSlots), int(st.get("points", 0)), int(st.get("level", 1)), null, opts.lang)
	_text(Vector2(16, 30), str(h.hearts), 22, Color("e0566b"))
	draw_rect(Rect2(16, 42, 160, 10), COLOR_OFF)
	draw_rect(Rect2(16, 42, 1.6 * float(str(h.food_width).replace("%", "")), 10), Color("d8a24a"))
	_text(Vector2(186, 52), str(h.food_text), 14, COLOR_DIM)
	_text(Vector2(16, 80), "%s %s %s" % [h.sun, h.day, h.time], 16)
	var y := 104.0
	for line in h.effects:
		_text(Vector2(16, y), str(line), 14, COLOR_WARN)
		y += 20.0
	if str(h.protection) != "":
		_text(Vector2(16, y), str(h.protection), 14)
	if not opts.paused:
		for b in buttons():
			_draw_button(b)
	_text(Vector2(866, 34), opts.view().hud.zoomValue, 14, COLOR_DIM)
	for i in r.hotbar.size():
		var s: Dictionary = r.hotbar[i]
		var box := Rect2(392 + i * 84, 640, 80, 40)
		var active := str(s.cls).contains("active")
		var locked := str(s.cls).contains("locked")
		draw_rect(box, COLOR_BUTTON if not locked else COLOR_OFF)
		if active:
			draw_rect(box, COLOR_TARGET, false, 2.0)
		_text(box.position + Vector2(6, 16), str(s.key), 12, COLOR_DIM)
		_text(box.position + Vector2(6, 34), str(s.label), 13, COLOR_DIM if locked else COLOR_TEXT, 72)
	_text(Vector2(910, 660), str(r.bag), 16)
	_text(Vector2(910, 680), "%s   %s" % [r.points, r.level], 13, COLOR_DIM)
	_text(Vector2(16, 690), str(r.journal), 13, COLOR_DIM, 360)
	_text(Vector2(16, 710), hud.controller_text, 12, COLOR_DIM)
	if not hud.toast_hidden:
		draw_rect(Rect2(340, 150, 600, 40), Color(0, 0, 0, 0.55))
		_text(Vector2(356, 176), hud.toast_text, 16, COLOR_TEXT, 580)
	if not opts.paused:
		_text(Vector2(440, 620), prompt_text(), 16, COLOR_TARGET, 420)


func _draw_menu() -> void:
	draw_rect(Rect2(0, 0, 1280, 720), Color(0, 0, 0, 0.45))
	draw_rect(PANEL, COLOR_PANEL)
	if title.paused:
		_text(PANEL.position + Vector2(40, 50), TitleScreen.TEXT[opts.lang]["newgame_eyebrow"], 14, COLOR_DIM)
		_text(PANEL.position + Vector2(40, 84), TitleScreen.TEXT[opts.lang]["newgame_title"], 26)
		for b in buttons():
			_draw_button(b)
			if b[0] == title.focus:
				var o: Array = A11y.outline(true, false)
				draw_rect((b[1] as Rect2).grow(4.5), _rgb(str(o[2])), false, 3.0)
		return
	var m = opts.view().modal
	if m == null:
		return
	if m.has("eyebrow"):
		_text(PANEL.position + Vector2(40, 50), str(m.eyebrow), 14, COLOR_DIM)
		_text(PANEL.position + Vector2(40, 84), str(m.title), 26)
	else:
		_text(PANEL.position + Vector2(40, 84), opts.menu_kind, 26)
	for b in buttons():
		_draw_button(b)
	var y := PANEL.position.y + 520.0
	if m.has("notes"):
		var top := 150.0 if m.buttons.is_empty() else 520.0
		y = PANEL.position.y + top - float(m.get("scroll", 0.0))
		for line in m.notes:
			if y > PANEL.position.y + 100 and y < PANEL.end.y - 40:
				_text(Vector2(PANEL.position.x + 40, y), str(line), 14, COLOR_TEXT, 1000)
			y += 24.0
	if opts.menu_kind == "bag":
		var items := bag_items()
		var labels := A11y.bag_labels(_bag_only(), _names_in_language())
		_text(PANEL.position + Vector2(40, 120), "demo: up / down pick, Enter or A drops one", 14, COLOR_DIM)
		for i in items.size():
			var row := Rect2(PANEL.position.x + 40, PANEL.position.y + 140 + i * 34, 420, 30)
			draw_rect(row, COLOR_BUTTON)
			if i == bag_index:
				draw_rect(row.grow(3), _rgb(str(A11y.outline(true, false)[2])), false, 3.0)
			_text(row.position + Vector2(10, 21), "%s  %d" % [_names_in_language().get(items[i], items[i]), int(st.inventory[items[i]])], 15)
		_text(PANEL.position + Vector2(520, 160), ", ".join(labels), 13, COLOR_DIM, 500)
		_text(PANEL.position + Vector2(520, 200), bag_feedback, 14, COLOR_TARGET, 500)
	elif opts.menu_kind == "chest":
		_text(PANEL.position + Vector2(40, 140), "demo: the chest's moves are play_rules.gd's (ninth slice) and are not drawn here", 14, COLOR_DIM, 1000)
	elif not (opts.menu_kind in Options.MODELLED_MENUS):
		_text(PANEL.position + Vector2(40, 140), "demo: this menu's contents belong to another package and are not drawn here", 14, COLOR_DIM, 1000)
	_text(Vector2(PANEL.position.x + 40, PANEL.end.y - 16), str(m.hint), 14, COLOR_DIM, 1000)


func _draw_demo_strip() -> void:
	draw_rect(Rect2(0, 696, 1280, 24), Color(0, 0, 0, 0.6))
	var s := "DEMO | preset F%d | F1 to F4 presets, F5 save, F6 +600 s, F9 reload | lang %s | saves %d" % [preset + 1, A11y.page_lang(opts.lang, true), saves_written]
	if not log_lines.is_empty():
		s += " | " + str(log_lines[-1])
	_text(Vector2(400, 713), s, 12, COLOR_DIM, 876)
