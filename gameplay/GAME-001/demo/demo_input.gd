extends RefCounted
## DEMO ONLY. Input actions for the placeholder menu, added at runtime so
## project.godot stays short. Stick threshold 0.40 as in browser 0.6.
## The demo_* actions change the fixture while the menu is open. They are
## test controls, not a proposal for the game's button layout.

const DEADZONE := 0.4


static func install() -> void:
	_action("menu_up", [_key(KEY_UP), _key(KEY_W), _button(JOY_BUTTON_DPAD_UP), _axis(JOY_AXIS_LEFT_Y, -1.0)])
	_action("menu_down", [_key(KEY_DOWN), _key(KEY_S), _button(JOY_BUTTON_DPAD_DOWN), _axis(JOY_AXIS_LEFT_Y, 1.0)])
	_action("menu_confirm", [_key(KEY_ENTER), _key(KEY_KP_ENTER), _key(KEY_SPACE), _button(JOY_BUTTON_A)])
	_action("category_prev", [_key(KEY_Q), _key(KEY_PAGEUP), _axis(JOY_AXIS_TRIGGER_LEFT, 1.0)])
	_action("category_next", [_key(KEY_E), _key(KEY_PAGEDOWN), _axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)])
	_action("demo_free_room", [_key(KEY_F), _button(JOY_BUTTON_X)])
	_action("demo_fill_room", [_key(KEY_G), _button(JOY_BUTTON_Y)])
	_action("demo_place", [_key(KEY_T), _button(JOY_BUTTON_LEFT_SHOULDER)])
	_action("demo_fuel", [_key(KEY_R), _button(JOY_BUTTON_RIGHT_SHOULDER)])
	_action("demo_scenario", [_key(KEY_TAB), _button(JOY_BUTTON_BACK)])


static func _action(name: StringName, events: Array) -> void:
	if InputMap.has_action(name):
		InputMap.erase_action(name)
	InputMap.add_action(name, DEADZONE)
	for e in events:
		InputMap.action_add_event(name, e)


static func _key(code: Key) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.device = -1
	return e


static func _button(button: JoyButton) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = button
	e.device = -1
	return e


static func _axis(axis: JoyAxis, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	e.device = -1
	return e
