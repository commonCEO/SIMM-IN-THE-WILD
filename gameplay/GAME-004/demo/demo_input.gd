extends RefCounted
## DEMO ONLY. Input actions for the placeholder terrain grid, added at runtime
## so project.godot stays short. The game controls copy browser 0.6:
## WASD or arrows move, E interacts (and jumps with no target), F jumps,
## Space swings the tool, Z / V turn the view; on the pad the left stick
## moves, A interacts (and jumps with no target), X swings, D-pad left /
## right turn the view. The left stick is read in step_demo.gd from the raw
## axis events with the browser deadzone 0.18. The demo_* and scenario_*
## actions are test controls, not a proposal for the button layout.

const DEADZONE := 0.4


static func install() -> void:
	_action("move_left", [_key(KEY_A), _key(KEY_LEFT)])
	_action("move_right", [_key(KEY_D), _key(KEY_RIGHT)])
	_action("move_up", [_key(KEY_W), _key(KEY_UP)])
	_action("move_down", [_key(KEY_S), _key(KEY_DOWN)])
	_action("interact", [_key(KEY_E), _button(JOY_BUTTON_A)])
	_action("jump", [_key(KEY_F)])
	_action("swing", [_key(KEY_SPACE), _button(JOY_BUTTON_X)])
	_action("camera_left", [_key(KEY_Z), _button(JOY_BUTTON_DPAD_LEFT)])
	_action("camera_right", [_key(KEY_V), _button(JOY_BUTTON_DPAD_RIGHT)])
	_action("demo_skill", [_key(KEY_K), _button(JOY_BUTTON_Y)])
	_action("demo_pause", [_key(KEY_P), _key(KEY_ESCAPE), _button(JOY_BUTTON_START)])
	_action("demo_language", [_key(KEY_L), _button(JOY_BUTTON_BACK)])
	_action("demo_reset", [_key(KEY_BACKSPACE), _button(JOY_BUTTON_LEFT_SHOULDER)])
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
