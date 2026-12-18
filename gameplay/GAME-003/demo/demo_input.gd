extends RefCounted
## DEMO ONLY. Input actions for the placeholder crystal hall, added at runtime
## so project.godot stays short. Stick and trigger threshold 0.40 as in browser
## 0.6. Only "take" is a game control; the demo_* and scenario_* actions are
## test controls that stand in for eating, gathering, walking to the other cave,
## time passing and checkpoints. They are not a proposal for the button layout.

const DEADZONE := 0.4


static func install() -> void:
	_action("take", [_key(KEY_ENTER), _key(KEY_KP_ENTER), _key(KEY_SPACE), _key(KEY_E), _button(JOY_BUTTON_A)])
	_action("demo_eat", [_key(KEY_X), _button(JOY_BUTTON_X)])
	_action("demo_gather", [_key(KEY_G), _button(JOY_BUTTON_Y)])
	_action("demo_cave", [_key(KEY_C), _button(JOY_BUTTON_LEFT_SHOULDER)])
	_action("demo_time", [_key(KEY_H), _button(JOY_BUTTON_RIGHT_SHOULDER)])
	_action("demo_save", [_key(KEY_K), _button(JOY_BUTTON_DPAD_UP)])
	_action("demo_load", [_key(KEY_O), _button(JOY_BUTTON_DPAD_DOWN)])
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
