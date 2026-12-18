extends Control
## DEMO ONLY. Placeholder quest journal and mock dialog drawn from
## journal_controller.gd. Keyboard, mouse and controller. No art, no saves,
## no file access. Lines marked DEMO are test shortcuts, not game controls.

const MockWorld := preload("res://fixtures/mock_world.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Journal := preload("res://journal.gd")
const Controller := preload("res://demo/journal_controller.gd")
const DemoInput := preload("res://demo/demo_input.gd")

## Browser 0.6 menu timing: first step at once, repeat after 260 ms, then every 85 ms.
const REPEAT_DELAY := 0.26
const REPEAT_RATE := 0.085

const BUTTON_ACTIONS := [
	"menu_confirm", "menu_back", "journal_toggle", "demo_talk", "demo_gather",
	"demo_free_room", "demo_find_stone", "demo_language", "scenario_prev", "scenario_next",
]

const HELP := {
	"et": "Üles/alla, W/S, D-pad, vasak kang: vali sõber · A/Enter/Space: vaata (päevikus) või anna (dialoogis) · B/Esc: tagasi · J/I/View: päevik\nDEMO: X/T räägi · Y/G korja 1 puuduvat · RB/F 20 kirstu · LB/R leia 20 kivi · LT/RT, PgUp/PgDn/Tab, 0 kuni 8: stsenaarium · Start/L: keel",
	"en": "Up/down, W/S, D-pad, left stick: choose a friend · A/Enter/Space: inspect (journal) or hand in (dialog) · B/Esc: back · J/I/View: journal\nDEMO: X/T talk · Y/G gather 1 missing · RB/F 20 to chest · LB/R find 20 stone · LT/RT, PgUp/PgDn/Tab, 0 to 8: scenario · Start/L: language",
}

const COLOR_BG := Color("1d2a22")
const COLOR_PANEL := Color("2b3b30")
const COLOR_FOCUS := Color("f1d793")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const STATE_COLORS := {
	"missing": Color("a9b3a4"),
	"space_blocked": Color("f0a868"),
	"ready": Color("9fd89a"),
	"completed": Color("c9c3e8"),
}

var world
var ctl
var step_count := 0

var _held := {}
var _hold_dir := 0
var _hold_time := 0.0
var _next_repeat := REPEAT_DELAY

var _title: Label
var _scenario_label: Label
var _journal_box: Control
var _row_panels := {}
var _row_labels := {}
var _rows_box: VBoxContainer
var _detail: Label
var _bag: Label
var _message: Label
var _tracker: Label
var _help: Label
var _dialog: PanelContainer
var _dialog_text: Label
var _dialog_button: Label
var _dialog_result: Label


func _ready() -> void:
	DemoInput.install()
	world = MockWorld.new()
	ctl = Controller.new(world)
	_build_ui()
	load_scenario("Tühi")


func load_scenario(name: String) -> void:
	ctl.load_scenario(name)
	_redraw()


func _process(delta: float) -> void:
	tick(delta)


func _unhandled_input(event: InputEvent) -> void:
	if handle_event(event):
		get_viewport().set_input_as_handled()


## Returns true when the event was used. Tests call this directly.
func handle_event(ev: InputEvent) -> bool:
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var k: int = ev.physical_keycode
		if k >= KEY_0 and k < KEY_0 + Scenarios.ORDER.size():
			load_scenario(Scenarios.ORDER[k - KEY_0])
			return true
	# A stick event matches both directions, so every action is checked.
	var used := false
	for action in ["menu_up", "menu_down"]:
		if ev.is_action(action):
			used = true
			var d := -1 if action == "menu_up" else 1
			if _edge(ev, action):
				_step(d)
				_hold_dir = d
				_hold_time = 0.0
				_next_repeat = REPEAT_DELAY
			elif not _held.get(action, false) and _hold_dir == d:
				_hold_dir = 0
	for action in BUTTON_ACTIONS:
		if ev.is_action(action):
			used = true
			if _edge(ev, action):
				_do(action)
	return used


## True only on the change from released to pressed. Key echo, a held pad
## button, repeated stick motion past the threshold and trigger noise do not
## count again.
func _edge(ev: InputEvent, action: String) -> bool:
	var down := ev.is_action_pressed(action, true)
	var was: bool = _held.get(action, false)
	_held[action] = down
	return down and not was


func _do(action: String) -> void:
	match action:
		"menu_confirm":
			ctl.confirm()
		"menu_back":
			ctl.back()
			_hold_dir = 0
		"journal_toggle":
			ctl.toggle_journal()
			_hold_dir = 0
		"demo_talk":
			ctl.talk()
			_hold_dir = 0
		"demo_gather":
			ctl.gather()
		"demo_free_room":
			ctl.free_room()
		"demo_find_stone":
			ctl.find_stone()
		"demo_language":
			ctl.toggle_language()
		"scenario_prev", "scenario_next":
			var i: int = Scenarios.ORDER.find(ctl.scenario)
			var d := -1 if action == "scenario_prev" else 1
			ctl.load_scenario(Scenarios.ORDER[posmod(i + d, Scenarios.ORDER.size())])
	_redraw()


func tick(delta: float) -> void:
	if _hold_dir == 0:
		return
	_hold_time += delta
	while _hold_time >= _next_repeat:
		_step(_hold_dir)
		_next_repeat += REPEAT_RATE


func _step(d: int) -> void:
	step_count += 1
	ctl.move(d)
	_redraw()


## Mouse: a click on a row selects it. It never pays.
func focus_row(id: String) -> void:
	ctl.set_focus(id)
	_redraw()


func _on_row_input(event: InputEvent, id: String) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		focus_row(id)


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


func _panel_style(border: Color, width: int) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = COLOR_PANEL
	sb.border_color = border
	sb.set_border_width_all(width)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 12
	sb.content_margin_right = 12
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	return sb


func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)

	_title = _label(self, 22, COLOR_TEXT)
	_title.position = Vector2(24, 14)
	_scenario_label = _label(self, 16, COLOR_DIM)
	_scenario_label.position = Vector2(24, 46)

	_tracker = _label(self, 22, COLOR_FOCUS)
	_tracker.position = Vector2(24, 84)

	_journal_box = Control.new()
	_journal_box.position = Vector2(0, 0)
	_journal_box.size = Vector2(1280, 720)
	_journal_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_journal_box)

	_rows_box = VBoxContainer.new()
	_rows_box.position = Vector2(24, 80)
	_rows_box.custom_minimum_size = Vector2(640, 0)
	_rows_box.add_theme_constant_override("separation", 6)
	_journal_box.add_child(_rows_box)
	for id in Journal.ORDER:
		var p := PanelContainer.new()
		p.custom_minimum_size = Vector2(640, 52)
		p.mouse_filter = Control.MOUSE_FILTER_STOP
		p.gui_input.connect(_on_row_input.bind(id))
		_rows_box.add_child(p)
		var l := _label(p, 17, COLOR_TEXT, true)
		_row_panels[id] = p
		_row_labels[id] = l

	var dp := PanelContainer.new()
	dp.position = Vector2(684, 80)
	dp.custom_minimum_size = Vector2(572, 352)
	dp.add_theme_stylebox_override("panel", _panel_style(COLOR_DIM, 1))
	_journal_box.add_child(dp)
	_detail = _label(dp, 17, COLOR_TEXT, true)
	_detail.custom_minimum_size = Vector2(548, 0)
	_detail.size_flags_vertical = Control.SIZE_SHRINK_BEGIN

	_bag = _label(self, 15, COLOR_DIM, true)
	_bag.position = Vector2(24, 470)
	_bag.custom_minimum_size = Vector2(640, 0)
	_bag.size = Vector2(640, 90)

	_message = _label(self, 17, COLOR_FOCUS, true)
	_message.position = Vector2(684, 448)
	_message.custom_minimum_size = Vector2(572, 0)
	_message.size = Vector2(572, 90)

	_help = _label(self, 14, COLOR_DIM, true)
	_help.position = Vector2(24, 640)
	_help.custom_minimum_size = Vector2(1232, 0)
	_help.size = Vector2(1232, 70)

	_dialog = PanelContainer.new()
	_dialog.position = Vector2(220, 150)
	_dialog.custom_minimum_size = Vector2(840, 330)
	_dialog.add_theme_stylebox_override("panel", _panel_style(COLOR_FOCUS, 3))
	add_child(_dialog)
	var dv := VBoxContainer.new()
	dv.add_theme_constant_override("separation", 10)
	_dialog.add_child(dv)
	_dialog_text = _label(dv, 18, COLOR_TEXT, true)
	_dialog_text.custom_minimum_size = Vector2(800, 0)
	_dialog_button = _label(dv, 20, COLOR_FOCUS)
	_dialog_result = _label(dv, 18, STATE_COLORS["space_blocked"], true)
	_dialog_result.custom_minimum_size = Vector2(800, 0)


func _redraw() -> void:
	if _title == null:
		return
	var lang: String = ctl.lang
	var s: Dictionary = ctl.summary()
	_title.text = "%s · %s" % [Journal.text(lang, "title"), s["header"]]
	_scenario_label.text = "%s · %s · %s" % [ctl.t("scenario") % ctl.scenario, lang.to_upper(), "XP %d" % world.xp]

	_journal_box.visible = ctl.journal_open
	_tracker.visible = not ctl.journal_open
	if s["tracker"] != "":
		_tracker.text = "%s  (J / View)" % s["tracker"]
	else:
		_tracker.text = "%s  (J / View)" % Journal.text(lang, "journal")

	for row in ctl.rows():
		var id: String = row["id"]
		var focused: bool = id == ctl.focus_id
		_row_labels[id].text = ("> " if focused else "  ") + row["text"]
		_row_labels[id].add_theme_color_override("font_color", STATE_COLORS.get(row["state"], COLOR_TEXT) if not focused else COLOR_FOCUS)
		_row_panels[id].add_theme_stylebox_override("panel", _panel_style(COLOR_FOCUS if focused else COLOR_PANEL, 3 if focused else 1))

	var d: Dictionary = ctl.focused()
	_detail.text = _detail_text(d, lang)

	var items := PackedStringArray()
	for k in world.bag:
		items.append("%s %d" % [Journal.item_name(ctl.names(), k), int(world.bag[k])])
	var chest := PackedStringArray()
	for k in world.chest:
		chest.append("%s %d" % [Journal.item_name(ctl.names(), k), int(world.chest[k])])
	_bag.text = "%s %d/%d: %s\n%s: %s" % [
		"SELJAKOTT" if lang == "et" else "BACKPACK", MockWorld.used_slots(world.bag), world.slots,
		", ".join(items) if not items.is_empty() else "-",
		"KIRST" if lang == "et" else "CHEST", ", ".join(chest) if not chest.is_empty() else "-",
	]
	_message.text = ctl.message
	_help.text = HELP[lang]

	_dialog.visible = ctl.dialog_id != ""
	if _dialog.visible:
		var dd: Dictionary = ctl.dialog()
		if dd["state"] == Journal.COMPLETED:
			_dialog_text.text = "%s · %s\n\n%s\n%s%s\n%s" % [dd["name"], dd["role"], ctl.t("thanks"), ctl.t("gave_you"), dd["reward_text"], ctl.t("bye")]
			_dialog_button.text = ""
			_dialog_result.text = dd["follow_up"]
		else:
			_dialog_text.text = "%s · %s\n\n%s\n\n%s\n%s%s" % [dd["name"], dd["role"], dd["task"], dd["target"], dd["reward_title"], dd["reward_text"]]
			var on: bool = ctl.button_enabled()
			_dialog_button.text = ("[A] " if on else "[ - ] ") + ctl.t("button")
			_dialog_button.add_theme_color_override("font_color", COLOR_FOCUS if on else COLOR_DIM)
			_dialog_result.text = "" if dd["state"] == Journal.READY else dd["action"]


func _detail_text(d: Dictionary, lang: String) -> String:
	if d.is_empty():
		return ""
	var lines := PackedStringArray()
	lines.append("%s · %s" % [d["name"], d["role"]])
	lines.append(d["label"])
	lines.append("")
	if d["where"] != "":
		lines.append(d["where"])
	if d["state"] != Journal.COMPLETED:
		lines.append(d["task"])
		lines.append(d["target"])
	lines.append(d["action"])
	if d["state"] != Journal.COMPLETED:
		lines.append(d["reward_title"] + d["reward_text"])
	if d["follow_up"] != "":
		lines.append("")
		lines.append(d["follow_up"])
	return "\n".join(lines)
