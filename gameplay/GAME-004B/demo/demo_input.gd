extends RefCounted
## DEMO ONLY. Input actions for the placeholder target map, added at runtime so
## project.godot stays short. These are test controls for this folder, not a
## proposal for the game's button layout, and nothing outside this folder reads them.
##
## Copied from browser 0.6: WASD or arrows and the left stick move, E and pad A
## interact (src/game.js:532, :566), Space and pad X use the tool (:532, :566),
## LB / RB change the tool (:569), the right stick aims (:573).
## Demo only: T / G change the tool on the keyboard, J / K turn the aim in place
## of the mouse, M or pad Y cycles the HUD mode, L or Back changes the language,
## Backspace or D-pad down restarts the map, PgUp / PgDn / Tab, D-pad left / right
## and the digits 1 to 6 change the map. Both sticks are read from the raw axis
## events in target_demo.gd.

const DEADZONE := 0.5


static func install() -> void:
	_action("move_left", [_key(KEY_A), _key(KEY_LEFT)])
	_action("move_right", [_key(KEY_D), _key(KEY_RIGHT)])
	_action("move_up", [_key(KEY_W), _key(KEY_UP)])
	_action("move_down", [_key(KEY_S), _key(KEY_DOWN)])
	_action("interact", [_key(KEY_E), _button(JOY_BUTTON_A)])
	_action("use_tool", [_key(KEY_SPACE), _button(JOY_BUTTON_X)])
	_action("tool_next", [_key(KEY_T), _button(JOY_BUTTON_RIGHT_SHOULDER)])
	_action("tool_prev", [_key(KEY_G), _button(JOY_BUTTON_LEFT_SHOULDER)])
	_action("demo_aim_left", [_key(KEY_J)])
	_action("demo_aim_right", [_key(KEY_K)])
	_action("demo_mode", [_key(KEY_M), _button(JOY_BUTTON_Y)])
	_action("demo_language", [_key(KEY_L), _button(JOY_BUTTON_BACK)])
	_action("demo_reset", [_key(KEY_BACKSPACE), _button(JOY_BUTTON_DPAD_DOWN)])
	_action("map_prev", [_key(KEY_PAGEUP), _button(JOY_BUTTON_DPAD_LEFT)])
	_action("map_next", [_key(KEY_PAGEDOWN), _key(KEY_TAB), _button(JOY_BUTTON_DPAD_RIGHT)])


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
