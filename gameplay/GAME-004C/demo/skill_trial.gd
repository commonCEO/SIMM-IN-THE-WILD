extends Control
## DEMO ONLY. A trial bench for the 13 browser 0.6 skills, not a production menu.
## Left: the skill tree laid out as the browser draws it at 1920 × 1080, scaled to 0.6, and
## below it the trial for the focused skill. Right: the browser's detail panel text, the
## last toast and a log. Keyboard and controller; the checkpoint lives in memory only.
##
## Copied from browser 0.6: arrows or WASD move (game.js:529), D-pad or the left stick past
## 0.40 with a repeat at 260 ms and then every 85 ms (game.js:553-561), Enter, Space or
## pad A learn. Demo only: X / pad X trial, C / pad Y context, F5 / LB save, F9 / RB load,
## Backspace new game, 1 to 4 or pad Start start presets, P / RT +35 XP, L / Back language.

const Rules := preload("res://skill_rules.gd")
const Effects := preload("res://skill_effects.gd")
const Controller := preload("res://demo/trial_controller.gd")
const DemoText := preload("res://demo/demo_text.gd")

const TREE_AT := Vector2(20, 88)
const TREE_SIZE := Vector2(770, 352)
const TREE_SCALE := 0.6
const TREE_ORIGIN := Vector2(98, 62)
const TRACE_ROWS := 8

const COLOR_BG := Color("17201f")
const COLOR_PANEL := Color("243331")
const COLOR_NODE := Color("2f4542")
const COLOR_OWNED := Color("3d5b3f")
const COLOR_LOCKED := Color("1f2a29")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const COLOR_FOCUS := Color("f1d793")
const COLOR_GOOD := Color("9fd39a")
const COLOR_WARN := Color("f0a868")

const MOVE_KEYS := {
	KEY_UP: Vector2i(0, -1), KEY_W: Vector2i(0, -1), KEY_DOWN: Vector2i(0, 1), KEY_S: Vector2i(0, 1),
	KEY_LEFT: Vector2i(-1, 0), KEY_A: Vector2i(-1, 0), KEY_RIGHT: Vector2i(1, 0), KEY_D: Vector2i(1, 0),
}
const DPAD := {
	JOY_BUTTON_DPAD_UP: Vector2i(0, -1), JOY_BUTTON_DPAD_DOWN: Vector2i(0, 1),
	JOY_BUTTON_DPAD_LEFT: Vector2i(-1, 0), JOY_BUTTON_DPAD_RIGHT: Vector2i(1, 0),
}

var trial
var auto_frames := true
var _held := {}
var _dpad := Vector2i.ZERO
var _stick := Vector2.ZERO
var _rt := false
var _dir := Vector2i.ZERO
var _held_ms := 0.0
var _next_ms := 0.0

var _tree: Control
var _title: Label
var _state: Label
var _stock: Label
var _lines := {}
var _trace: Array = []
var _log_rows: Array = []
var _button_box: PanelContainer


func _ready() -> void:
	trial = Controller.new()
	_build_ui()
	_redraw()


func _process(delta: float) -> void:
	if auto_frames:
		tick(delta)


## One frame of held pad direction: the first move happens on press, the next after
## 260 ms, then one every 85 ms (game.js:553-561). Tests call this directly.
func tick(dt: float) -> void:
	_set_dir(_wanted_dir())
	if _dir == Vector2i.ZERO:
		return
	_held_ms += dt * 1000.0
	if _held_ms >= _next_ms:
		_next_ms += Rules.REPEAT_NEXT_MS
		trial.move(_dir.x, _dir.y)
		_redraw()


## Left stick position. Tests call this; real sticks arrive as motion events.
func stick(v: Vector2) -> void:
	_stick = v


func _wanted_dir() -> Vector2i:
	if _dpad != Vector2i.ZERO:
		return _dpad
	return Rules.stick_direction(_stick.x, _stick.y)


func _set_dir(d: Vector2i) -> void:
	if d == _dir:
		return
	_dir = d
	_held_ms = 0.0
	_next_ms = Rules.REPEAT_FIRST_MS
	if d != Vector2i.ZERO:
		trial.move(d.x, d.y)
		_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventJoypadMotion:
		match ev.axis:
			JOY_AXIS_LEFT_X:
				_stick.x = ev.axis_value
			JOY_AXIS_LEFT_Y:
				_stick.y = ev.axis_value
			JOY_AXIS_TRIGGER_RIGHT:
				var down: bool = ev.axis_value > 0.5
				if down and not _rt:
					trial.give_xp(35)
					_redraw()
				_rt = down
			_:
				return false
		return true
	if ev is InputEventKey:
		var code: int = ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode
		if not _edge("key%d" % code, ev.pressed and not ev.echo):
			return true
		return _key(code)
	if ev is InputEventJoypadButton:
		var b: int = ev.button_index
		if DPAD.has(b):
			_held["pad%d" % b] = ev.pressed
			_dpad = Vector2i.ZERO
			for k in DPAD:
				if _held.get("pad%d" % k, false):
					_dpad = DPAD[k]
			_set_dir(_wanted_dir())
			return true
		if not _edge("pad%d" % b, ev.pressed):
			return true
		return _button(b)
	return false


## True only when this key or button goes from up to down. Echo and a held
## button do not count again; each key and button is tracked on its own.
func _edge(src: String, down: bool) -> bool:
	var was: bool = _held.get(src, false)
	_held[src] = down
	return down and not was


func _key(code: int) -> bool:
	if MOVE_KEYS.has(code):
		trial.move(MOVE_KEYS[code].x, MOVE_KEYS[code].y)
	elif code in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]:
		trial.learn()
	elif code == KEY_X:
		trial.trial()
	elif code == KEY_C:
		trial.cycle_context()
	elif code == KEY_F5:
		trial.save_checkpoint()
	elif code == KEY_F9:
		trial.load_checkpoint()
	elif code == KEY_BACKSPACE:
		trial.reset()
	elif code >= KEY_1 and code < KEY_1 + Controller.START_ORDER.size():
		trial.load_start(Controller.START_ORDER[code - KEY_1])
	elif code == KEY_P:
		trial.give_xp(35)
	elif code == KEY_L:
		trial.toggle_lang()
	else:
		return false
	_redraw()
	return true


func _button(b: int) -> bool:
	match b:
		JOY_BUTTON_A:
			trial.learn()
		JOY_BUTTON_X:
			trial.trial()
		JOY_BUTTON_Y:
			trial.cycle_context()
		JOY_BUTTON_LEFT_SHOULDER:
			trial.save_checkpoint()
		JOY_BUTTON_RIGHT_SHOULDER:
			trial.load_checkpoint()
		JOY_BUTTON_START:
			trial.next_start()
		JOY_BUTTON_BACK:
			trial.toggle_lang()
		_:
			return false
	_redraw()
	return true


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


func _style(bg: Color, border: Color, width := 2) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(width)
	sb.set_corner_radius_all(8)
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func _panel(at: Vector2, size_px: Vector2, border: Color) -> VBoxContainer:
	var panel := PanelContainer.new()
	panel.position = at
	panel.custom_minimum_size = size_px
	panel.size = size_px
	panel.add_theme_stylebox_override("panel", _style(COLOR_PANEL, border))
	add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 3)
	panel.add_child(box)
	return box


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	_title = _label(self, 20, COLOR_FOCUS)
	_title.position = Vector2(20, 8)
	_state = _label(self, 15, COLOR_TEXT)
	_state.position = Vector2(20, 38)
	_stock = _label(self, 13, COLOR_DIM)
	_stock.position = Vector2(20, 62)
	_tree = Control.new()
	_tree.position = TREE_AT
	_tree.custom_minimum_size = TREE_SIZE
	_tree.size = TREE_SIZE
	_tree.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tree.draw.connect(_draw_tree)
	add_child(_tree)

	var trial_box := _panel(Vector2(20, 448), Vector2(770, 262), COLOR_DIM)
	_lines.trial_head = _label(trial_box, 17, COLOR_FOCUS)
	_lines.trial_need = _label(trial_box, 15, COLOR_GOOD, true)
	_lines.trace_head = _label(trial_box, 15, COLOR_DIM)
	for i in TRACE_ROWS:
		_trace.append(_label(trial_box, 15, COLOR_TEXT))

	var detail := _panel(Vector2(806, 88), Vector2(454, 330), COLOR_FOCUS)
	_lines.eyebrow = _label(detail, 13, COLOR_DIM)
	_lines.title = _label(detail, 18, COLOR_TEXT)
	_lines.points = _label(detail, 15, COLOR_FOCUS)
	_lines.branch = _label(detail, 13, COLOR_DIM)
	_lines.name = _label(detail, 22, COLOR_TEXT)
	_lines.description = _label(detail, 15, COLOR_TEXT, true)
	_lines.rank = _label(detail, 15, COLOR_DIM)
	_lines.status = _label(detail, 15, COLOR_TEXT, true)
	_button_box = PanelContainer.new()
	detail.add_child(_button_box)
	_lines.button = _label(_button_box, 16, COLOR_FOCUS)
	_lines.button.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER

	_lines.toast = _label(self, 16, COLOR_FOCUS)
	_lines.toast.position = Vector2(806, 426)
	var log_box := _panel(Vector2(806, 456), Vector2(454, 150), COLOR_DIM)
	_lines.log_head = _label(log_box, 13, COLOR_DIM)
	for i in Controller.LOG_LINES:
		var l := _label(log_box, 13, COLOR_TEXT)
		l.clip_text = true
		l.custom_minimum_size = Vector2(426, 0)
		_log_rows.append(l)
	_lines.help = _label(self, 12, COLOR_DIM, true)
	_lines.help.position = Vector2(806, 628)
	_lines.help.custom_minimum_size = Vector2(454, 0)
	_lines.help.size = Vector2(454, 84)


func _redraw() -> void:
	if _title == null:
		return
	var tx: Dictionary = DemoText.TEXT[trial.lang]
	var bt: Dictionary = Rules.TEXT[trial.lang]
	var p: Dictionary = trial.progression
	_title.text = tx.title
	_state.text = tx.state % [tx.starts[trial.start_name], tx.contexts[trial.context_name], int(p.level), int(p.xp), Rules.xp_to_next(int(p.level)), int(p.points), int(p.health), Rules.max_health(p.skills, Effects.flag(trial.ctx(), "charm"))]
	var tree_text: String = tx.stump if trial.tree_is_stump else tx.tree_hp % trial.tree_hp
	_stock.text = tx.stock % [trial.stock.wood, trial.stock.fish, trial.stock.slab, trial.stock.berries, tree_text, trial.hp_text(trial.wolf_hp), tx.yes if trial.checkpoint_text != "" else tx.no]

	var pn := Rules.panel(p, trial.focus, trial.lang)
	_lines.eyebrow.text = pn.eyebrow
	_lines.title.text = pn.title
	_lines.points.text = pn.points_line
	_lines.branch.text = pn.branch
	_lines.name.text = pn.name
	_lines.description.text = pn.description
	_lines.rank.text = pn.rank
	_lines.status.text = pn.status
	_lines.button.text = pn.button
	_lines.button.add_theme_color_override("font_color", COLOR_DIM if pn.button_disabled else COLOR_BG)
	_button_box.add_theme_stylebox_override("panel", _style(COLOR_LOCKED if pn.button_disabled else COLOR_FOCUS, COLOR_DIM if pn.button_disabled else COLOR_FOCUS))
	_lines.toast.text = trial.toast

	_lines.trial_head.text = tx.trial_head % bt.names[trial.focus]
	var need := Effects.needs(trial.focus, trial.ctx())
	if need.is_empty():
		_lines.trial_need.text = tx.trial_ready
		_lines.trial_need.add_theme_color_override("font_color", COLOR_GOOD)
	else:
		var names := []
		for n in need:
			names.append(tx.needs[n])
		_lines.trial_need.text = tx.trial_waits % ", ".join(names)
		_lines.trial_need.add_theme_color_override("font_color", COLOR_WARN)
	var full: bool = Rules.rank(p, trial.focus) >= int(Rules.node(trial.focus).max)
	var tr: Array = trial.focus_trace()
	_lines.trace_head.text = tx.trace_none if tr.is_empty() else (tx.trace_last if full else tx.trace_next)
	for i in TRACE_ROWS:
		if i < tr.size():
			_trace[i].text = tx.trace_row % [tx.probes[tr[i].probe], trial.num_text(tr[i].before), trial.num_text(tr[i].after)]
		else:
			_trace[i].text = ""

	_lines.log_head.text = tx.log_head
	for i in _log_rows.size():
		var k: int = trial.lines.size() - 1 - i
		_log_rows[i].text = trial.lines[k] if k >= 0 else ""
		_log_rows[i].add_theme_color_override("font_color", COLOR_TEXT if i == 0 else COLOR_DIM)
	_lines.help.text = tx.help
	_tree.queue_redraw()


func node_rect(id: String) -> Rect2:
	var r: Dictionary = Rules.LAYOUT_1920[id]
	var c := TREE_ORIGIN + Vector2(float(r.cx) - 232.0, float(r.cy) - 453.0) * TREE_SCALE
	var s := Vector2(float(r.w), float(r.h)) * TREE_SCALE
	return Rect2(c - s / 2.0, s)


func _draw_tree() -> void:
	var font := ThemeDB.fallback_font
	var p: Dictionary = trial.progression
	var bt: Dictionary = Rules.TEXT[trial.lang]
	for root in Rules.ROOTS:
		var rr := node_rect(root)
		_tree.draw_string(font, Vector2(rr.position.x, 14), bt.branches[Rules.node(root).branch], HORIZONTAL_ALIGNMENT_LEFT, rr.size.x, 13, COLOR_DIM)
		var last := rr
		for s in Rules.SKILLS:
			if s.requires == root:
				var cr := node_rect(s.id)
				if cr.position.y > last.position.y:
					last = cr
		var x := rr.position.x + 10.0
		_tree.draw_line(Vector2(x, rr.end.y), Vector2(x, last.position.y + last.size.y / 2.0), COLOR_DIM, 2.0)
	for id in Rules.menu_order():
		var r := node_rect(id)
		var mark := Rules.node_mark(p, id)
		var bg := COLOR_NODE
		if mark == "🔒":
			bg = COLOR_LOCKED
		elif Rules.rank(p, id) > 0:
			bg = COLOR_OWNED
		var focused: bool = id == trial.focus
		var border := COLOR_FOCUS if focused else (COLOR_GOOD if mark == "+" else COLOR_DIM)
		_tree.draw_style_box(_style(bg, border, 4 if focused else 2), r)
		var text_color := COLOR_DIM if mark == "🔒" else COLOR_TEXT
		_tree.draw_string(font, r.position + Vector2(10, 24), bt.names[id], HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 20, 15, text_color)
		_tree.draw_string(font, r.position + Vector2(10, r.size.y - 12), "%d / %d" % [Rules.rank(p, id), int(Rules.node(id).max)], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, text_color)
		_draw_mark(mark, r.position + Vector2(r.size.x - 22, r.size.y - 18))


## The browser's node marks drawn as shapes, so no emoji font is needed.
func _draw_mark(mark: String, c: Vector2) -> void:
	match mark:
		"🔒":
			_tree.draw_rect(Rect2(c + Vector2(-7, -2), Vector2(14, 10)), COLOR_DIM)
			_tree.draw_arc(c + Vector2(0, -2), 5.0, PI, TAU, 10, COLOR_DIM, 2.0)
		"✓":
			_tree.draw_polyline(PackedVector2Array([c + Vector2(-7, 0), c + Vector2(-2, 5), c + Vector2(8, -6)]), COLOR_GOOD, 3.0)
		"+":
			_tree.draw_line(c + Vector2(-7, 0), c + Vector2(7, 0), COLOR_FOCUS, 3.0)
			_tree.draw_line(c + Vector2(0, -7), c + Vector2(0, 7), COLOR_FOCUS, 3.0)
