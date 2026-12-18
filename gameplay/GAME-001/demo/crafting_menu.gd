extends Control
## DEMO ONLY. Placeholder crafting menu that draws from menu_model.gd.
## Keyboard, mouse and controller. No art, no saves, no file access.
## The demo_* actions change the fixture while the menu stays open.

const MockState := preload("res://fixtures/mock_state.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const MenuModel := preload("res://demo/menu_model.gd")
const DemoInput := preload("res://demo/demo_input.gd")

## Browser 0.6 menu timing: first step at once, repeat after 260 ms, then every 85 ms.
const REPEAT_DELAY := 0.26
const REPEAT_RATE := 0.085

const PLACES := [["bench"], ["fire"], ["furnace"], []]
const PLACE_NAMES := ["meisterdamislaua juures", "lõkke juures", "sulatusahju juures", "jaamadest eemal"]

const COLOR_BG := Color("1d2a22")
const COLOR_PANEL := Color("2b3b30")
const COLOR_FOCUS := Color("f1d793")
const COLOR_TEXT := Color("eef0e6")
const COLOR_DIM := Color("a9b3a4")
const COLOR_BLOCK := Color("f0a868")
const COLOR_READY := Color("9fd89a")

var state
var model
var scenario := "Algus"
var place := 0
var step_count := 0

var _held := {}
var _hold_dir := 0
var _hold_time := 0.0
var _next_repeat := REPEAT_DELAY

var _tabs: Label
var _rows: VBoxContainer
var _bag_title: Label
var _bag_grid: GridContainer
var _chest_label: Label
var _detail_name: Label
var _detail_body: Label
var _detail_reason: Label
var _status: Label
var _message: Label


func _ready() -> void:
	DemoInput.install()
	state = MockState.new()
	model = MenuModel.new(state, {})
	_build_ui()
	load_scenario("Algus")


func load_scenario(name: String) -> void:
	scenario = name
	var ctx: Dictionary = Scenarios.apply(state, name)
	place = 3
	for i in PLACES.size():
		if PLACES[i] == ctx.near:
			place = i
	model.set_context(ctx)
	model.message = "Stsenaarium %s laaditud." % name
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
		if k >= KEY_0 and k <= KEY_6:
			load_scenario(Scenarios.ORDER[k - KEY_0])
			return true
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
	for action in ["category_prev", "category_next"]:
		if ev.is_action(action):
			used = true
			if _edge(ev, action):
				model.switch_category(-1 if action == "category_prev" else 1)
				_redraw()
	if used:
		return true
	if ev.is_action_pressed("menu_confirm", false):
		confirm()
		return true
	if ev.is_action_pressed("demo_free_room", false):
		_free_room()
		return true
	if ev.is_action_pressed("demo_fill_room", false):
		_fill_room()
		return true
	if ev.is_action_pressed("demo_place", false):
		_next_place()
		return true
	if ev.is_action_pressed("demo_fuel", false):
		_toggle_fuel()
		return true
	if ev.is_action_pressed("demo_scenario", false):
		var i: int = Scenarios.ORDER.find(scenario)
		load_scenario(Scenarios.ORDER[(i + 1) % Scenarios.ORDER.size()])
		return true
	return false


## True only on the change from released to pressed. Key echo, repeated
## stick motion past the threshold and trigger noise do not count again.
func _edge(ev: InputEvent, action: String) -> bool:
	var down := ev.is_action_pressed(action, true)
	var was: bool = _held.get(action, false)
	_held[action] = down
	return down and not was


func tick(delta: float) -> void:
	if _hold_dir == 0:
		return
	_hold_time += delta
	while _hold_time >= _next_repeat:
		_step(_hold_dir)
		_next_repeat += REPEAT_RATE


func _step(d: int) -> void:
	step_count += 1
	if model.move(d):
		_redraw()


func confirm() -> Dictionary:
	var result: Dictionary = model.confirm()
	_redraw()
	return result


func focus_row(i: int) -> void:
	if model.set_focus(i):
		_redraw()


func _free_room() -> void:
	var item: String = state.biggest_item()
	var amount := mini(MockState.STACK, int(state.bag.get(item, 0)))
	if item != "" and state.move_to_chest(item, amount):
		model.message = "Demo: %d %s viidi kasti." % [amount, MockState.NAMES.get(item, item)]
	else:
		model.message = "Demo: kotis pole midagi viia."
	_after_world_change()


func _fill_room() -> void:
	if state.add_found("stone", MockState.STACK):
		model.message = "Demo: leidsid 20 kivi."
	else:
		model.message = "Demo: seljakott on täis, kivid jäid maha."
	_after_world_change()


func _next_place() -> void:
	place = (place + 1) % PLACES.size()
	model.context = {"near": (PLACES[place] as Array).duplicate(), "chest": true}
	model.message = "Demo: Simm on %s." % PLACE_NAMES[place]
	_after_world_change()


func _toggle_fuel() -> void:
	var lit: bool = float(state.fuel.fire) > 0.0 or float(state.fuel.furnace) > 0.0
	state.fuel = {"fire": 0.0 if lit else 120.0, "furnace": 0.0 if lit else 120.0}
	model.message = "Demo: jaamade kütus %s." % ("otsas" if lit else "120 s")
	_after_world_change()


func _after_world_change() -> void:
	var keep: String = model.message
	model.refresh()
	model.message = keep
	_redraw()


# ---------------------------------------------------------------- drawing

func _build_ui() -> void:
	var bg := ColorRect.new()
	bg.color = COLOR_BG
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)

	var outer := MarginContainer.new()
	outer.set_anchors_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right", "top", "bottom"]:
		outer.add_theme_constant_override("margin_" + side, 20)
	add_child(outer)

	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	outer.add_child(column)

	_tabs = _label("", 22, COLOR_FOCUS)
	column.add_child(_tabs)

	var body := HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation", 14)
	column.add_child(body)

	var left := _panel(body, 0.95)
	_bag_title = _label("", 18, COLOR_TEXT)
	left.add_child(_bag_title)
	_bag_grid = GridContainer.new()
	_bag_grid.columns = 5
	_bag_grid.add_theme_constant_override("h_separation", 4)
	_bag_grid.add_theme_constant_override("v_separation", 4)
	left.add_child(_bag_grid)
	_chest_label = _label("", 15, COLOR_DIM)
	_chest_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	left.add_child(_chest_label)

	var middle := _panel(body, 1.0)
	middle.add_child(_label("RETSEPTID", 18, COLOR_TEXT))
	_rows = VBoxContainer.new()
	_rows.add_theme_constant_override("separation", 6)
	middle.add_child(_rows)

	var right := _panel(body, 1.05)
	_detail_name = _label("", 22, COLOR_FOCUS)
	right.add_child(_detail_name)
	_detail_body = _label("", 16, COLOR_TEXT)
	_detail_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	right.add_child(_detail_body)
	_detail_reason = _label("", 18, COLOR_BLOCK)
	_detail_reason.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	right.add_child(_detail_reason)
	var button := Button.new()
	button.text = "Valmista (A / Enter)"
	button.focus_mode = Control.FOCUS_NONE
	button.pressed.connect(confirm)
	right.add_child(button)

	_message = _label("", 18, COLOR_FOCUS)
	column.add_child(_message)
	_status = _label("", 14, COLOR_DIM)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	column.add_child(_status)


func _panel(parent: Control, ratio: float) -> VBoxContainer:
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	panel.size_flags_stretch_ratio = ratio
	var style := StyleBoxFlat.new()
	style.bg_color = COLOR_PANEL
	style.set_corner_radius_all(8)
	style.set_content_margin_all(12)
	panel.add_theme_stylebox_override("panel", style)
	parent.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	panel.add_child(box)
	return box


func _label(text: String, size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l


func _redraw() -> void:
	if _rows == null:
		return
	var titles := PackedStringArray()
	for i in MenuModel.CATEGORIES.size():
		var t: String = MenuModel.CATEGORIES[i].title
		titles.append("[ %s ]" % t if i == model.category else t)
	_tabs.text = "LT / Q   " + "    ".join(titles) + "   RT / E"

	for child in _rows.get_children():
		_rows.remove_child(child)
		child.queue_free()
	for i in model.ids().size():
		_rows.add_child(_row_node(model.row(i), i))

	_bag_title.text = "SELJAKOTT  %d/%d" % [MockState.used_slots(state.bag), state.slots]
	for child in _bag_grid.get_children():
		_bag_grid.remove_child(child)
		child.queue_free()
	var stacks := []
	for item in state.bag:
		var left := int(state.bag[item])
		while left > 0:
			stacks.append([item, mini(left, MockState.STACK)])
			left -= MockState.STACK
	for i in state.slots:
		_bag_grid.add_child(_cell(stacks[i] if i < stacks.size() else []))
	var chest_parts := PackedStringArray()
	for item in state.chest:
		chest_parts.append("%s %d" % [MockState.NAMES.get(item, item), int(state.chest[item])])
	_chest_label.text = "Kast lähedal: " + (", ".join(chest_parts) if chest_parts.size() > 0 else "tühi")

	var d: Dictionary = model.details()
	if d.is_empty():
		_detail_name.text = ""
		_detail_body.text = ""
		_detail_reason.text = ""
	else:
		_detail_name.text = d.name
		var lines := PackedStringArray()
		lines.append("Annab: %s" % d.output)
		lines.append("Koht: %s" % MockState.STATION_NAMES.get(d.station, d.station))
		lines.append("")
		for line in d.lines:
			lines.append("%s: vaja %d, kaasas %d, kastis %d, kokku %d" % [line.name, line.need, line.bag, line.chest, line.total])
		_detail_body.text = "\n".join(lines)
		_detail_reason.text = "Valmis. A / Enter valmistab ühe korra." if d.ready else d.reason
		_detail_reason.add_theme_color_override("font_color", COLOR_READY if d.ready else COLOR_BLOCK)

	_message.text = model.message
	_status.text = ("Stsenaarium %s · Simm on %s · lõke %d s · ahi %d s\n" % [scenario, PLACE_NAMES[place], int(state.fuel.fire), int(state.fuel.furnace)]
		+ "Klaviatuur: nooled või W/S fookus · Enter või tühik valmistab · Q/E kategooria · F vii virn kasti · G leia 20 kivi · T asukoht · R kütus · Tab või 0 kuni 6 stsenaarium\n"
		+ "Pult: rist või vasak kang fookus · A valmistab · LT/RT kategooria · X vii virn kasti · Y leia 20 kivi · LB asukoht · RB kütus · View stsenaarium")


func _row_node(r: Dictionary, i: int) -> Control:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color("3a4d3f") if r.focused else Color("26352b")
	style.set_corner_radius_all(6)
	style.set_content_margin_all(8)
	if r.focused:
		style.set_border_width_all(3)
		style.border_color = COLOR_FOCUS
	panel.add_theme_stylebox_override("panel", style)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.gui_input.connect(_on_row_input.bind(i))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 2)
	panel.add_child(box)
	box.add_child(_label(r.name, 18, COLOR_TEXT if r.ready else COLOR_DIM))
	var status := _label("Valmis" if r.ready else r.reason, 14, COLOR_READY if r.ready else COLOR_BLOCK)
	status.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	status.clip_text = true
	box.add_child(status)
	return panel


func _cell(stack: Array) -> Control:
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(68, 46)
	var style := StyleBoxFlat.new()
	style.bg_color = Color("1f2b23") if stack.is_empty() else Color("4a5a3e")
	style.set_corner_radius_all(4)
	style.set_content_margin_all(3)
	panel.add_theme_stylebox_override("panel", style)
	if not stack.is_empty():
		var l := _label("%s\n%d" % [MockState.NAMES.get(stack[0], stack[0]), stack[1]], 11, COLOR_TEXT)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		l.clip_text = true
		panel.add_child(l)
	return panel


## Mouse click selects a row for inspection. Hover does nothing. Neither crafts.
func _on_row_input(ev: InputEvent, i: int) -> void:
	if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		focus_row(i)
