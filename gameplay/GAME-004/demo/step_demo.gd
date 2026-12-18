extends Control
## DEMO ONLY. Placeholder top-down grid drawn from step_controller.gd. Cell
## colour and digit show the logical level, dark lines mark level changes.
## Keyboard and controller. No art, no world scale, no saves, no file access.

const Policy := preload("res://step_policy.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Progress := preload("res://fixtures/progress.gd")
const Controller := preload("res://demo/step_controller.gd")
const DemoInput := preload("res://demo/demo_input.gd")

const MOVES := ["move_left", "move_right", "move_up", "move_down"]
const ACTIONS := [
	"move_left", "move_right", "move_up", "move_down",
	"interact", "jump", "swing", "camera_left", "camera_right",
	"demo_skill", "demo_pause", "demo_language", "demo_reset",
	"scenario_prev", "scenario_next",
]

const CELL := 48.0
const MAP_AT := Vector2(40, 84)

const HELP := {
	"et": "MÄNG: WASD / nooled / vasak kang liigu · E / A suhtle, sihtmärgita hüppa · F hüppa · Tühik / X löö · Z / V, D-pad ←/→ pööra vaadet\nDEMO: K / Y kuluta punkt · P / Esc / Start paus · L / Back keel · Backspace / LB algusesse · PgUp / PgDn / Tab, LT / RT, 1 kuni 8 kaart",
	"en": "GAME: WASD / arrows / left stick move · E / A interact, jump with no target · F jump · Space / X swing · Z / V, D-pad ←/→ turn the view\nDEMO: K / Y spend a point · P / Esc / Start pause · L / Back language · Backspace / LB back to start · PgUp / PgDn / Tab, LT / RT, 1 to 8 map",
}

const TEXT := {
	"et": {
		"title": "GAME-004 · SAMM JA HÜPE (BRAUSER 0.6)",
		"level": "Tase: %d",
		"jump_on": "Hüpe: %.2f s jäänud",
		"jump_off": "Hüpe: ei",
		"origin": "Hüppe algtase: %s",
		"ceiling": "Kõrgeim lubatud tase: %d",
		"skills": "%s: %d / 2 · %s: %d / 3 · Punkte: %d",
		"view": "Vaade: %s",
		"step": "Viimane samm: x %s, y %s",
		"press": "Viimane vajutus: %s",
		"counts": "Hüppeid %d · sihtmärke %d · hüpe ei alanud %d · ignoreeritud %d",
		"cooldown": "Tööriista taastumine: %.2f s",
		"boat": "PAADIS: liigub ainult merevees, hüpet pole",
		"cave": "KOOBAS: tasemeid ei kontrollita, vaade ei pöördu",
		"paused": "PAUS: hüppe taimer jookseb edasi",
		"none": "-",
		"dirs": ["PÕHI", "IDA", "LÕUNA", "LÄÄS"],
		"steps": {"ok": "lubatud", "blocked": "takistus", "ledge": "aste", "": "-"},
		"presses": {"jump": "hüpe", "target": "sihtmärk: %s", "refused": "hüpet ei alustatud", "ignored": "E / A ootab tööriista taastumist", "paused": "paus", "": "-"},
	},
	"en": {
		"title": "GAME-004 · STEP AND JUMP (BROWSER 0.6)",
		"level": "Level: %d",
		"jump_on": "Jump: %.2f s left",
		"jump_off": "Jump: no",
		"origin": "Takeoff level: %s",
		"ceiling": "Highest allowed level: %d",
		"skills": "%s: %d / 2 · %s: %d / 3 · Points: %d",
		"view": "View: %s",
		"step": "Last step: x %s, y %s",
		"press": "Last press: %s",
		"counts": "Jumps %d · targets %d · no jump started %d · ignored %d",
		"cooldown": "Tool cooldown: %.2f s",
		"boat": "IN THE BOAT: moves on sea water only, no jump",
		"cave": "CAVE: levels are not checked, the view does not turn",
		"paused": "PAUSED: the jump timer keeps running",
		"none": "-",
		"dirs": ["NORTH", "EAST", "SOUTH", "WEST"],
		"steps": {"ok": "allowed", "blocked": "blocked", "ledge": "ledge", "": "-"},
		"presses": {"jump": "jump", "target": "target: %s", "refused": "no jump started", "ignored": "E / A waits for the tool cooldown", "paused": "paused", "": "-"},
	},
}

const LEVEL_COLORS := ["5f8f4e", "78a65a", "97bb68", "b9cd7e", "d8dc9e", "eee6c0"]
const COLOR_BG := Color("17201f")
const COLOR_PANEL := Color("243331")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const COLOR_FOCUS := Color("f1d793")
const COLOR_WARN := Color("f0a868")

var ctl
var auto_frames := true
var _held := {}
var _stick := Vector2.ZERO

var _map: Control
var _title: Label
var _scenario: Label
var _prompt: Label
var _prompt_box: PanelContainer
var _lines := {}
var _help: Label


func _ready() -> void:
	DemoInput.install()
	ctl = Controller.new()
	_build_ui()
	load_scenario(Scenarios.ORDER[0])


func load_scenario(id: String) -> void:
	ctl.load_scenario(id)
	_redraw()


func _process(delta: float) -> void:
	if auto_frames:
		step(delta)


## One frame with the current held keys and stick. Tests call this directly.
func step(dt: float) -> void:
	ctl.frame(dt, input_now())
	_redraw()


func input_now() -> Vector2:
	return Policy.input_vector(is_down("move_left"), is_down("move_right"), is_down("move_up"), is_down("move_down"), _stick)


func is_down(action: String) -> bool:
	return not (_held.get(action, {}) as Dictionary).is_empty()


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.physical_keycode
		if k >= KEY_1 and k < KEY_1 + Scenarios.ORDER.size():
			load_scenario(Scenarios.ORDER[k - KEY_1])
			return true
	if ev is InputEventJoypadMotion and (ev.axis == JOY_AXIS_LEFT_X or ev.axis == JOY_AXIS_LEFT_Y):
		if ev.axis == JOY_AXIS_LEFT_X:
			_stick.x = ev.axis_value
		else:
			_stick.y = ev.axis_value
		return true
	var used := false
	for action in ACTIONS:
		if ev.is_action(action):
			used = true
			if _edge(ev, action) and not MOVES.has(action):
				_do(action)
	return used


## True only when this key or button goes from released to pressed. Key echo
## and a held pad button do not count again. Each key and button is tracked
## on its own, as browser keydown and readPad do, so E and pad A are separate.
func _edge(ev: InputEvent, action: String) -> bool:
	var src := _source(ev)
	var held: Dictionary = _held.get(action, {})
	var was := held.has(src)
	if ev.is_action_pressed(action, true):
		held[src] = true
	else:
		held.erase(src)
	_held[action] = held
	return held.has(src) and not was


func _source(ev: InputEvent) -> String:
	if ev is InputEventKey:
		return "key%d" % ev.physical_keycode
	if ev is InputEventJoypadButton:
		return "pad%d" % ev.button_index
	if ev is InputEventJoypadMotion:
		return "axis%d" % ev.axis
	return "other"


func _do(action: String) -> void:
	match action:
		"interact":
			ctl.press(Policy.K_INTERACT)
		"jump":
			ctl.press(Policy.K_JUMP)
		"swing":
			ctl.swing()
		"camera_left":
			ctl.rotate_camera(-1)
		"camera_right":
			ctl.rotate_camera(1)
		"demo_skill":
			ctl.spend_point()
		"demo_pause":
			ctl.toggle_pause()
		"demo_language":
			ctl.toggle_language()
		"demo_reset":
			ctl.reset_position()
		"scenario_prev", "scenario_next":
			var i: int = Scenarios.ORDER.find(ctl.scenario)
			var d := -1 if action == "scenario_prev" else 1
			ctl.load_scenario(Scenarios.ORDER[posmod(i + d, Scenarios.ORDER.size())])
	_redraw()


# ------------------------------------------------------------------ drawing

func _label(parent: Node, size_px: int, color: Color, wrap := false) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size_px)
	l.add_theme_color_override("font_color", color)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	parent.add_child(l)
	return l


func _panel_style(border: Color) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = COLOR_PANEL
	sb.border_color = border
	sb.set_border_width_all(2)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_title = _label(self, 22, COLOR_FOCUS)
	_title.position = Vector2(40, 16)
	_scenario = _label(self, 18, COLOR_TEXT)
	_scenario.position = Vector2(40, 50)
	_map = Control.new()
	_map.position = MAP_AT
	_map.custom_minimum_size = Vector2(CELL * 12, CELL * 12)
	_map.size = _map.custom_minimum_size
	_map.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_map.draw.connect(_draw_map)
	add_child(_map)
	_prompt_box = PanelContainer.new()
	_prompt_box.position = Vector2(650, 84)
	_prompt_box.custom_minimum_size = Vector2(590, 52)
	_prompt_box.add_theme_stylebox_override("panel", _panel_style(COLOR_FOCUS))
	add_child(_prompt_box)
	_prompt = _label(_prompt_box, 22, COLOR_FOCUS)
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var panel := PanelContainer.new()
	panel.position = Vector2(650, 148)
	panel.custom_minimum_size = Vector2(590, 380)
	panel.add_theme_stylebox_override("panel", _panel_style(COLOR_DIM))
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	panel.add_child(box)
	for key in ["level", "jump", "origin", "ceiling", "skills", "view", "step", "press", "counts", "cooldown", "mode"]:
		_lines[key] = _label(box, 17, COLOR_TEXT, true)
	_help = _label(self, 15, COLOR_DIM, true)
	_help.position = Vector2(650, 540)
	_help.custom_minimum_size = Vector2(590, 0)
	_help.size = Vector2(590, 140)


func _redraw() -> void:
	if _title == null:
		return
	var lang: String = ctl.lang
	var t: Dictionary = TEXT[lang]
	var v: Dictionary = ctl.view()
	_title.text = t.title
	_scenario.text = "%d / %d · %s" % [Scenarios.ORDER.find(ctl.scenario) + 1, Scenarios.ORDER.size(), Scenarios.TITLE[lang][ctl.scenario]]
	_prompt.text = v.prompt
	_prompt_box.visible = v.prompt_visible
	_lines.level.text = t.level % v.level
	_lines.jump.text = t.jump_on % v.jump_left if v.jumping else t.jump_off
	_lines.jump.add_theme_color_override("font_color", COLOR_FOCUS if v.jumping else COLOR_TEXT)
	_lines.origin.text = t.origin % (t.none if v.origin == null else str(v.origin))
	_lines.ceiling.text = t.ceiling % v.ceiling
	_lines.skills.text = t.skills % [Progress.NAME[lang].leap, v.leap, Progress.NAME[lang].gather, v.gather, v.points]
	_lines.view.text = t.view % t.dirs[v.camera]
	var m: Dictionary = ctl.last_move
	_lines.step.text = t.step % [t.steps[String(m.get("x", ""))], t.steps[String(m.get("y", ""))]]
	var lp: String = ctl.last_press
	var shown: String = t.presses[lp]
	if lp == Policy.P_TARGET:
		shown = shown % String(ctl.last_target.get("label", ""))
	_lines.press.text = t.press % shown
	var c: Dictionary = ctl.counts
	_lines.counts.text = t.counts % [c.jump, c.target, c.refused, c.ignored]
	_lines.cooldown.text = t.cooldown % v.cooldown
	var mode := ""
	if v.paused:
		mode = t.paused
	elif v.boat:
		mode = t.boat
	elif v.place == Policy.CAVE:
		mode = t.cave
	_lines.mode.text = mode
	_lines.mode.add_theme_color_override("font_color", COLOR_WARN)
	_help.text = HELP[lang]
	_map.queue_redraw()


## World point (tiles) to map pixels, turned by the view like browser
## projectPoint so that "up" on the keys stays up on the screen.
func _to_screen(p: Vector2) -> Vector2:
	var size: Vector2 = Vector2(ctl.terrain.size)
	var c := size * 0.5
	var turn: int = int(ctl.body.camera) if ctl.body.place == Policy.OUTSIDE else 0
	return (Policy.rotate_vector(p - c, turn) + c) * CELL


func _cell_poly(x: int, y: int) -> PackedVector2Array:
	return PackedVector2Array([
		_to_screen(Vector2(x, y)), _to_screen(Vector2(x + 1, y)),
		_to_screen(Vector2(x + 1, y + 1)), _to_screen(Vector2(x, y + 1)),
	])


func _draw_map() -> void:
	var tr_ = ctl.terrain
	var font := ThemeDB.fallback_font
	var cave: bool = ctl.body.place == Policy.CAVE
	for y in tr_.size.y:
		for x in tr_.size.x:
			var c := Vector2i(x, y)
			var level: int = tr_.level_of(c)
			var mark: String = tr_.mark_of(c)
			var col := Color(LEVEL_COLORS[mini(level, LEVEL_COLORS.size() - 1)])
			if cave:
				col = Color("4a4a52")
			match mark:
				"w":
					col = Color("4a86a8")
				"s":
					col = Color("2f6688")
				"#":
					col = Color("6b5844") if not cave else Color("26262c")
			_map.draw_colored_polygon(_cell_poly(x, y), col)
			var centre := _to_screen(Vector2(x + 0.5, y + 0.5))
			if mark == "t":
				_map.draw_circle(centre + Vector2(0, 6), 5, Color("5a3d24"))
				_map.draw_circle(centre - Vector2(0, 4), 15, Color("2f6b35"))
			elif mark == "b":
				_map.draw_circle(centre, 13, Color("3f7f3c"))
				for o in [Vector2(-5, -3), Vector2(4, -5), Vector2(1, 5)]:
					_map.draw_circle(centre + o, 3, Color("c2333f"))
			if not cave and mark != "s" and mark != "w":
				_map.draw_string(font, centre + Vector2(-20, -10), str(level), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0, 0, 0, 0.55))
	# Dark lines where the level changes between two cells: the ledges.
	if not cave:
		for y in tr_.size.y:
			for x in tr_.size.x:
				var here: int = tr_.level_of(Vector2i(x, y))
				if x + 1 < tr_.size.x and tr_.level_of(Vector2i(x + 1, y)) != here:
					_map.draw_line(_to_screen(Vector2(x + 1, y)), _to_screen(Vector2(x + 1, y + 1)), Color("1d2a1a"), 3.0)
				if y + 1 < tr_.size.y and tr_.level_of(Vector2i(x, y + 1)) != here:
					_map.draw_line(_to_screen(Vector2(x, y + 1)), _to_screen(Vector2(x + 1, y + 1)), Color("1d2a1a"), 3.0)
	_map.draw_rect(Rect2(Vector2.ZERO, Vector2(tr_.size) * CELL), COLOR_DIM, false, 2.0)
	var b: Dictionary = ctl.body
	var at := _to_screen(b.pos)
	if b.in_boat:
		_map.draw_colored_polygon(PackedVector2Array([at + Vector2(-20, 2), at + Vector2(20, 2), at + Vector2(13, 13), at + Vector2(-13, 13)]), Color("8a5a32"))
	var lift := 0.0
	if Policy.is_jumping(b):
		var f: float = 1.0 - float(b.jump) / Policy.JUMP_SECONDS
		lift = sin(f * PI) * 14.0
		_map.draw_circle(at, 9, Color(0, 0, 0, 0.35))
		_map.draw_arc(at - Vector2(0, lift), 17, -PI / 2, -PI / 2 + TAU * float(b.jump) / Policy.JUMP_SECONDS, 32, COLOR_FOCUS, 3.0)
	_map.draw_circle(at - Vector2(0, lift), 11, Color("e8eef2"))
	_map.draw_circle(at - Vector2(0, lift), 11, Color("1d2a1a"), false, 2.0)
