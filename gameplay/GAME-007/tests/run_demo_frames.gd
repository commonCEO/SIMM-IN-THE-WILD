extends SceneTree
## GAME-007 eleventh slice. From gameplay/GAME-007 run:
##   godot --headless --path . --script res://tests/run_demo_frames.gd
## Runs demo/page_demo.tscn over real frames, so that its _draw runs, and goes
## through each screen it has. Each step checks that the screen it opens was
## drawn to the end of _draw and that Godot logged no error meanwhile. Exit code 0 when every check passes, 1 otherwise. A
## headless run draws to no window; what the boxes look like is not checked.

const DemoScene := preload("res://demo/page_demo.tscn")
const WAIT := 4
const STEPS := [
	["the title, F1", "step_title", "title"],
	["the title with the art failed, F3", "step_art_failed", "title"],
	["a save that stops 0.6 at load", "step_stopped", "stopped"],
	["the new game question, F2 and pad Y", "step_question", "question"],
	["the room, F4 and Enter", "step_room", "play"],
	["the pause menu, Esc", "step_pause", "menu:pause"],
	["the language page", "step_language", "menu:language"],
	["the skills menu, not drawn by this page", "step_skills", "menu:skills"],
	["the help page", "step_help", "menu:help"],
	["the bag, I", "step_bag", "menu:bag"],
	["the bag after a Drop", "step_drop", "menu:bag"],
	["the chest", "step_chest", "menu:chest"],
	["playing in Estonian at the largest zoom", "step_estonian", "play"],
	["playing at night with the smallest zoom", "step_night", "play"],
	["walking with the pad", "step_walk", "play"],
]

## Counts the errors Godot logs (script errors and push_error). A script error
## stops only the function it is in; the caller goes on, so the draw counter
## alone does not see an error in a helper.
class ErrorCount extends Logger:
	var errors := 0
	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			errors += 1
	func _log_message(_message: String, _error: bool) -> void:
		pass

var errors := ErrorCount.new()
var errors_before := 0
var s
var step := 0
var wait := 0
var before := 0
var checks := 0
var failures := 0


func _initialize() -> void:
	OS.add_logger(errors)
	s = DemoScene.instantiate()
	s.auto_frames = false
	root.add_child(s)
	s.setup()


func _process(_delta: float) -> bool:
	if wait > 0:
		s.tick(1.0 / 60.0)
		wait -= 1
		if wait == 0:
			var want: String = STEPS[step][2]
			_check(s.screen() == want and int(s.drawn_screens.get(want, 0)) > before and errors.errors == errors_before,
				"%s: the screen is %s, drawn to the end %d times, %d errors logged" % [STEPS[step][0], s.screen(), int(s.drawn_screens.get(want, 0)) - before, errors.errors - errors_before])
			step += 1
		return false
	if step >= STEPS.size():
		_check(s.draws > STEPS.size(), "%d draws ran to the end" % s.draws)
		print("GAME-007 demo frames: %d steps, %d checks, %d failed" % [STEPS.size(), checks, failures])
		quit(1 if failures > 0 else 0)
		return false
	before = int(s.drawn_screens.get(STEPS[step][2], 0))
	errors_before = errors.errors
	call(STEPS[step][1])
	wait = WAIT
	return false


func _check(ok: bool, what: String) -> void:
	checks += 1
	print(("ok   " if ok else "FAIL ") + what)
	if not ok:
		failures += 1


func _key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.pressed = down
		s.handle_event(e)


func _pad(b: int, down: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = down
	s.handle_event(e)


func step_title() -> void:
	_key(KEY_F1)


func step_art_failed() -> void:
	_key(KEY_F3)


func step_stopped() -> void:
	for c in s.saves.load_cases:
		if c.id == "corrupt_buildings_null_v6":
			s.memory = {"simm-save-v1": c.raw}
	s.load_page()


func step_question() -> void:
	_key(KEY_F2)
	_pad(JOY_BUTTON_Y, true)
	s.tick(1.0 / 60.0)
	_pad(JOY_BUTTON_Y, false)


func step_room() -> void:
	_key(KEY_F4)
	_key(KEY_ENTER)


func step_pause() -> void:
	_key(KEY_ESCAPE)


func step_language() -> void:
	s.press("pauseLanguage")


func step_skills() -> void:
	s.press("closeModal")
	_key(KEY_ESCAPE)
	s.press("pauseSkills")


func step_help() -> void:
	s.press("closeModal")
	s.press("helpButton")


func step_bag() -> void:
	s.press("closeModal")
	_key(KEY_I)


func step_drop() -> void:
	_key(KEY_ENTER)


func step_chest() -> void:
	_key(KEY_ESCAPE)
	s.opts.open_modal("chest")


func step_estonian() -> void:
	s.press("closeModal")
	s.press("languageButton")
	s.press("et")
	s.press("closeModal")
	for i in 12:
		_key(KEY_EQUAL)


func step_night() -> void:
	s.st["time"] = 299.99
	for i in 12:
		_key(KEY_MINUS)


func step_walk() -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = JOY_AXIS_LEFT_X
	e.axis_value = 1.0
	s.handle_event(e)
