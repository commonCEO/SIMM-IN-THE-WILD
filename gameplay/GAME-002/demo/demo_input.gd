extends RefCounted
## DEMO ONLY. Input actions for the placeholder journal, added at runtime so
## project.godot stays short. Stick threshold 0.40 as in browser 0.6.
## The demo_* and scenario_* actions are test controls that stand in for
## walking to a friend, gathering or loading a bag. They are not a proposal
## for the game's button layout.

const DEADZONE := 0.4


static func install() -> void:
	_action("menu_up", [_key(KEY_UP), _key(KEY_W), _button(JOY_BUTTON_DPAD_UP), _axis(JOY_AXIS_LEFT_Y, -1.0)])
	_action("menu_down", [_key(KEY_DOWN), _key(KEY_S), _button(JOY_BUTTON_DPAD_DOWN), _axis(JOY_AXIS_LEFT_Y, 1.0)])
	_action("menu_confirm", [_key(KEY_ENTER), _key(KEY_KP_ENTER), _key(KEY_SPACE), _button(JOY_BUTTON_A)])
	_action("menu_back", [_key(KEY_ESCAPE), _key(KEY_BACKSPACE), _button(JOY_BUTTON_B)])
	_action("journal_toggle", [_key(KEY_J), _key(KEY_I), _button(JOY_BUTTON_BACK)])
	_action("demo_talk", [_key(KEY_T), _button(JOY_BUTTON_X)])
	_action("demo_gather", [_key(KEY_G), _button(JOY_BUTTON_Y)])
	_action("demo_free_room", [_key(KEY_F), _button(JOY_BUTTON_RIGHT_SHOULDER)])
	_action("demo_find_stone", [_key(KEY_R), _button(JOY_BUTTON_LEFT_SHOULDER)])
	_action("demo_language", [_key(KEY_L), _button(JOY_BUTTON_START)])
	_action("scenario_prev", [_key(KEY_PAGEUP), _axis(JOY_AXIS_TRIGGER_LEFT, 1.0)])
	_action("scenario_next", [_key(KEY_PAGEDOWN), _key(KEY_TAB), _axis(JOY_AXIS_TRIGGER_RIGHT, 1.0)])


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
