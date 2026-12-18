extends SceneTree
## GAME-002 headless tests. From gameplay/GAME-002 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Journal := preload("res://journal.gd")
const MockWorld := preload("res://fixtures/mock_world.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Controller := preload("res://demo/journal_controller.gd")
const DemoScene := preload("res://demo/journal_demo.tscn")

const RECORD_KEYS := [
	"completed", "fits_after_payment", "follow_up", "have", "id", "name", "offer_ok",
	"request", "reward", "role", "slots_short", "task", "where",
]
const SNAPSHOT_KEYS := ["bag", "chest", "completed", "slots", "xp"]

const TESTS := [
	"test_module_is_read_only",
	"test_state_comes_from_injected_flags",
	"test_expected_states_per_scenario",
	"test_anyo_three_space_cases",
	"test_four_ready_anyo_reachable",
	"test_all_six_ready_in_order",
	"test_alternate_record_order",
	"test_focus_kept_by_id",
	"test_preview_never_pays",
	"test_scene_navigation_never_pays",
	"test_scene_cancel_restores_focus",
	"test_scene_hand_in_once_per_press",
	"test_scene_space_blocked_then_room",
	"test_interrupted_completion",
	"test_bag_changes_while_dialog_open",
	"test_reload_from_snapshots",
	"test_completed_history_after_spending",
	"test_empty_and_full_bags",
	"test_trade_order_and_shared_space",
	"test_salty_chain",
	"test_scene_unseeded_path",
	"test_no_new_save_fields_or_pins",
	"test_strings_et_en",
	"test_scene_held_navigation",
	"test_scene_held_buttons_act_once",
	"test_scene_mouse_selects_only",
]

var _checks := 0
var _failures := 0
var _current := ""


func _initialize() -> void:
	# Start on the first frame so added scenes get _ready like in the game.
	process_frame.connect(_run, CONNECT_ONE_SHOT)


## A GDScript runtime error stops a test function without raising. Every test
## returns true as its last line, so a stopped test is counted as a failure.
func _run() -> void:
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-002: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func world_for(name: String):
	var w = MockWorld.new()
	Scenarios.apply(w, name)
	return w


func states(records: Array) -> Dictionary:
	var out := {}
	for id in Journal.ordered_ids(records):
		out[id] = Journal.state_of(Journal.find(records, id))
	return out


func row_text(records: Array, id: String, lang := "et") -> String:
	for r in Journal.rows(records, MockWorld.names(lang), lang):
		if r["id"] == id:
			return r["text"]
	return ""


func detail(records: Array, id: String, lang := "et") -> Dictionary:
	return Journal.details(Journal.find(records, id), MockWorld.names(lang), lang)


# ------------------------------------------------------------ module contract

func test_module_is_read_only() -> bool:
	var src := FileAccess.get_file_as_string("res://journal.gd")
	check(src != "", "module source is readable")
	for banned in ["class_name", "load(", "FileAccess", "ResourceSaver", "ConfigFile", "complete(", "offer(", "preview(", "STACK", "used_slots", "ceil("]:
		check(not src.contains(banned), "journal.gd has no %s" % banned)
	check(src.count("func ") == src.count("static func "), "every function is static: no state object")
	for name in Scenarios.ORDER:
		var w = world_for(name)
		for lang in ["et", "en"]:
			var records: Array = w.records(lang)
			var copy := records.duplicate(true)
			var snap: Dictionary = w.snapshot()
			var calls: int = w.complete_calls
			var ids := Journal.ordered_ids(records)
			Journal.rows(records, MockWorld.names(lang), lang)
			Journal.summary(records, lang)
			for id in ids:
				Journal.details(Journal.find(records, id), MockWorld.names(lang), lang)
				Journal.move_focus(ids, id, 1)
				Journal.keep_focus(ids, id)
			check(same(records, copy), "%s %s: records unchanged by the journal" % [name, lang])
			check(same(w.snapshot(), snap) and w.complete_calls == calls, "%s %s: world untouched by the journal" % [name, lang])
	return true


func test_state_comes_from_injected_flags() -> bool:
	var base := {"id": "anyo", "name": "ANYO", "request": {"crystal": 2}, "have": {"crystal": 5}, "reward": {"star": 4, "magicFlower": 3}}
	var r := base.duplicate(true)
	r["offer_ok"] = false
	r["fits_after_payment"] = true
	check(Journal.state_of(r) == Journal.MISSING, "five crystals in have but offer_ok false: missing")
	check(detail([r], "anyo")["action"] == "PUUDU", "missing with nothing to list says PUUDU, no invented count")
	r = base.duplicate(true)
	r["have"] = {"crystal": 0}
	r["offer_ok"] = true
	r["fits_after_payment"] = true
	check(Journal.state_of(r) == Journal.READY, "offer_ok and fits win over the have counts")
	r["fits_after_payment"] = false
	check(Journal.state_of(r) == Journal.SPACE_BLOCKED, "offer_ok without fit: space blocked")
	check(detail([r], "anyo")["action"] == "KOTT ON TÄIS. TEE SELJAKOTIS RUUMI.", "no slots_short given: general space line")
	r["completed"] = true
	r["offer_ok"] = false
	check(Journal.state_of(r) == Journal.COMPLETED, "completed wins over every other flag")
	check(Journal.state_of({}) == Journal.MISSING, "an empty record is missing, not ready")
	check(Journal.details({}, {}, "et").is_empty(), "no record, no details")
	check(Journal.ordered_ids([]).is_empty() and Journal.rows([], {}, "et").is_empty(), "no records, no rows")
	var s := Journal.summary([], "et")
	check(s["total"] == 0 and s["tracker"] == "", "no records, empty tracker")
	return true


func test_expected_states_per_scenario() -> bool:
	for name in Scenarios.ORDER:
		var w = world_for(name)
		for lang in ["et", "en"]:
			var records: Array = w.records(lang)
			check(same(states(records), Scenarios.EXPECTED[name]), "%s %s: states as worked out by hand" % [name, lang])
			for id in Scenarios.EXPECTED_SHORT.get(name, {}):
				check(int(Journal.find(records, id)["slots_short"]) == Scenarios.EXPECTED_SHORT[name][id], "%s: %s slots short" % [name, id])
			var s := Journal.summary(records, lang)
			check(s["ready"] + s["space_blocked"] + s["missing"] + s["completed"] == 6, "%s: every friend counted once" % name)
	return true


func test_anyo_three_space_cases() -> bool:
	var rows_et := []
	var rows_en := []
	var expected := [
		["ANYO · Kristall 2/2 · KOTT ON TÄIS · VAJA 2 KOHTA", "KOTT ON TÄIS. TASU JAOKS TEE VEEL 2 KOHTA VABAKS.", "space_blocked"],
		["ANYO · Kristall 2/2 · KOTT ON TÄIS · VAJA 1 KOHT", "KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS.", "space_blocked"],
		["ANYO · Kristall 2/2 · VALMIS ANDMA", "VALMIS ANDMA. MINE TEMA JUURDE.", "ready"],
	]
	var names := ["Anyo 340/3", "Anyo 320/3", "Anyo 320/2"]
	for i in 3:
		var w = world_for(names[i])
		check(MockWorld.used_slots(w.bag) == (20 if i == 0 else 19), "%s: slots used before the trade" % names[i])
		var records: Array = w.records("et")
		var a := Journal.find(records, "anyo")
		check(a["offer_ok"] == true, "%s: Anyo's items are in the bag" % names[i])
		check(row_text(records, "anyo") == expected[i][0], "%s: row %s" % [names[i], row_text(records, "anyo")])
		check(detail(records, "anyo")["action"] == expected[i][1], "%s: action line" % names[i])
		check(Journal.state_of(a) == expected[i][2], "%s: state" % names[i])
		rows_et.append(row_text(records, "anyo"))
		rows_en.append(row_text(w.records("en"), "anyo", "en"))
		var before: Dictionary = w.snapshot()
		var ok: bool = w.complete("anyo")
		check(ok == (i == 2), "%s: complete agrees with the journal" % names[i])
		if not ok:
			check(same(w.snapshot(), before), "%s: refused trade pays nothing" % names[i])
		else:
			check(int(w.bag.get("star", 0)) == 4 and int(w.bag.get("magicFlower", 0)) == 3 and not w.bag.has("crystal"), "320/2: both rewards in, both crystals out")
			check(MockWorld.used_slots(w.bag) == 20, "320/2: bag exactly full after the trade")
	check(rows_et[0] != rows_et[1] and rows_et[1] != rows_et[2] and rows_et[0] != rows_et[2], "the three Anyo rows differ in Estonian")
	check(rows_en[0] != rows_en[1] and rows_en[1] != rows_en[2] and rows_en[0] != rows_en[2], "the three Anyo rows differ in English")
	return true


func test_four_ready_anyo_reachable() -> bool:
	var w = world_for("Neli valmis")
	var records: Array = w.records("et")
	var s := Journal.summary(records, "et")
	check(s["ready"] == 4, "four ready")
	check(same(s["ready_ids"], ["ranger", "miner", "karjon", "anyo"]), "ready friends in list order")
	check(s["ready_ids"][3] == "anyo", "Anyo is the fourth ready friend")
	check(s["tracker"] == "VALMIS ANDMA: 4 · Seikluspäevik", "tracker names nobody: %s" % s["tracker"])
	var rows := Journal.rows(records, MockWorld.names("et"), "et")
	check(rows.size() == 6, "six rows")
	for r in rows:
		if s["ready_ids"].has(r["id"]):
			check(r["text"].ends_with("VALMIS ANDMA"), "%s row says VALMIS ANDMA" % r["id"])
	var ids := Journal.ordered_ids(records)
	var f: String = ids[0]
	var path := [f]
	for i in 5:
		f = Journal.move_focus(ids, f, 1)
		path.append(f)
	check(same(path, Journal.ORDER), "down reaches every friend in canonical order")
	check(path.find("anyo") == 4, "Anyo after four presses of down")
	check(row_text(records, "anyo") == "ANYO · Kristall 2/2 · VALMIS ANDMA", "Anyo shows 2/2 with three crystals")
	for id in s["ready_ids"]:
		check(w.complete(id), "%s trade goes through" % id)
	check(w.xp == 140 and w.payments == 4, "four trades, 35 XP each")
	return true


func test_all_six_ready_in_order() -> bool:
	var w = world_for("Kõik kuus")
	var records: Array = w.records("et")
	var s := Journal.summary(records, "et")
	check(s["ready"] == 6 and same(s["ready_ids"], Journal.ORDER), "all six ready in canonical order")
	var ids := Journal.ordered_ids(records)
	var f := "ranger"
	for i in 5:
		f = Journal.move_focus(ids, f, 1)
		check(f == Journal.ORDER[i + 1], "down step %d reaches %s" % [i + 1, Journal.ORDER[i + 1]])
	check(Journal.move_focus(ids, f, 1) == "diego", "down at Diego stays on Diego")
	for i in 5:
		f = Journal.move_focus(ids, f, -1)
		check(f == Journal.ORDER[4 - i], "up step %d reaches %s" % [i + 1, Journal.ORDER[4 - i]])
	check(Journal.move_focus(ids, f, -1) == "ranger", "up at Leina stays on Leina")
	for id in Journal.ORDER:
		check(w.complete(id), "%s trade goes through" % id)
	var after: Array = w.records("et")
	var s2 := Journal.summary(after, "et")
	check(s2["completed"] == 6 and s2["tracker"] == "", "all done: header counts six, tracker empty")
	check(s2["header"] == "VALMIS ANDMA: 0 · KOTT ON TÄIS: 0 · TEHTUD: 6/6", "header %s" % s2["header"])
	check(w.xp == 210, "six trades, 210 XP")
	return true


func test_alternate_record_order() -> bool:
	var records: Array = world_for("Neli valmis").records("et")
	var names := MockWorld.names("et")
	var rev := records.duplicate(true)
	rev.reverse()
	check(same(Journal.rows(rev, names, "et"), Journal.rows(records, names, "et")), "reversed input, same rows")
	check(same(Journal.summary(rev, "et"), Journal.summary(records, "et")), "reversed input, same summary")
	var mixed := [records[4], records[1], records[5], records[0], records[3], records[2]]
	check(same(Journal.ordered_ids(mixed), Journal.ORDER), "shuffled input, canonical order")
	var extra := records.duplicate(true)
	extra.insert(0, {"id": "visitor", "name": "VISITOR", "request": {}, "have": {}, "reward": {}, "offer_ok": false})
	var copy: Dictionary = records[4].duplicate(true)
	copy["name"] = "ANYO 2"
	extra.append(copy)
	extra.append({"name": "NO ID"})
	var ids := Journal.ordered_ids(extra)
	check(same(ids, Journal.ORDER + ["visitor"]), "unknown id after the six, repeated and empty ids skipped")
	check(Journal.find(extra, "anyo")["name"] == "ANYO", "first record with an id is used")
	check(Journal.rows(extra, names, "et").size() == 7, "seven rows")
	return true


func test_focus_kept_by_id() -> bool:
	var ctl = Controller.new(MockWorld.new())
	ctl.load_scenario("Neli valmis")
	check(ctl.focus_id == "ranger", "journal opens on the first row, not on a ready friend")
	for i in 4:
		ctl.move(1)
	check(ctl.focus_id == "anyo", "four steps reach Anyo")
	ctl.refresh()
	check(ctl.focus_id == "anyo", "refresh keeps Anyo")
	for name in ["Kõik kuus", "Tühi", "Anyo 340/3", "Anyo tehtud"]:
		ctl.load_scenario(name)
		check(ctl.focus_id == "anyo", "scenario %s keeps Anyo" % name)
	ctl.toggle_language()
	check(ctl.focus_id == "anyo" and ctl.lang == "en", "language switch keeps Anyo")
	check(ctl.message == "Scenario: Anyo tehtud", "message follows the language")
	ctl.toggle_journal()
	ctl.toggle_journal()
	check(ctl.focus_id == "anyo" and ctl.journal_open, "close and reopen keeps Anyo")
	check(Journal.keep_focus(["ranger", "miner"], "anyo") == "ranger", "missing id falls back to the first row")
	check(Journal.keep_focus([], "anyo") == "", "no rows, no focus")
	check(Journal.move_focus(Journal.ORDER, "unknown", 1) == "ranger", "unknown focus moves to the first row")
	check(Journal.move_focus([], "anyo", 1) == "", "no rows, no move")
	ctl.load_scenario("Neli valmis")
	ctl.talk()
	ctl.confirm()
	ctl.back()
	check(ctl.focus_id == "anyo", "after Anyo's trade focus stays on Anyo")
	check(Journal.state_of(Journal.find(ctl.records, "anyo")) == Journal.COMPLETED, "Anyo done")
	check(ctl.summary()["ready"] == 3, "the other three still ready; nothing moved focus to them")
	return true


func test_preview_never_pays() -> bool:
	for name in Scenarios.ORDER:
		var w = world_for(name)
		var before: Dictionary = w.snapshot()
		for id in Journal.ORDER:
			w.offer(id)
			w.preview(id)
		w.records("et")
		w.records("en")
		check(same(w.snapshot(), before), "%s: offer, preview and records leave the world as it was" % name)
		check(w.complete_calls == 0 and w.payments == 0, "%s: records never call complete" % name)
		for id in Journal.ORDER:
			var w2 = world_for(name)
			var done: bool = w2.completed.has(id)
			var o: bool = w2.offer(id)
			var p: Dictionary = w2.preview(id)
			var ok: bool = w2.complete(id)
			check(ok == (o and p["fits"] and not done), "%s %s: preview predicts complete" % [name, id])
	return true


# ------------------------------------------------------------ scene input

func _key(code: Key, pressed := true, echo := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = pressed
	e.echo = echo
	return e


func _button(b: JoyButton, pressed := true) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = pressed
	return e


func _axis(axis: JoyAxis, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	return e


func tap_key(scene, code: Key) -> void:
	scene.handle_event(_key(code))
	scene.handle_event(_key(code, false))


func tap_pad(scene, b: JoyButton) -> void:
	scene.handle_event(_button(b))
	scene.handle_event(_button(b, false))


func _scene():
	var scene = DemoScene.instantiate()
	root.add_child(scene)
	return scene


func _drop(scene) -> void:
	root.remove_child(scene)
	scene.free()


func test_scene_navigation_never_pays() -> bool:
	var scene = _scene()
	scene.load_scenario("Kõik kuus")
	var w = scene.world
	var before: Dictionary = w.snapshot()
	for i in 5:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	check(scene.ctl.focus_id == "diego", "D-pad down five times reaches Diego")
	for i in 5:
		tap_pad(scene, JOY_BUTTON_DPAD_UP)
	check(scene.ctl.focus_id == "ranger", "D-pad up five times returns to Leina")
	tap_pad(scene, JOY_BUTTON_A)
	check(scene.ctl.message.begins_with("VALITUD: LEINA"), "A in the journal inspects: %s" % scene.ctl.message)
	tap_key(scene, KEY_ENTER)
	tap_key(scene, KEY_SPACE)
	tap_key(scene, KEY_J)
	check(not scene.ctl.journal_open, "J closes the journal")
	tap_key(scene, KEY_J)
	tap_pad(scene, JOY_BUTTON_B)
	check(not scene.ctl.journal_open, "B closes the journal")
	tap_pad(scene, JOY_BUTTON_BACK)
	check(scene.ctl.journal_open, "View opens the journal")
	tap_key(scene, KEY_I)
	tap_key(scene, KEY_I)
	tap_pad(scene, JOY_BUTTON_START)
	tap_key(scene, KEY_L)
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	check(scene.ctl.scenario == "Anyo 340/3", "RT loads the next scenario")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 1.0))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 0.0))
	check(scene.ctl.scenario == "Kõik kuus", "LT goes back")
	check(w.complete_calls == 0 and w.payments == 0, "no complete call while moving, inspecting, opening and closing")
	check(same(w.snapshot(), before), "bag, chest, flags and XP unchanged")
	check(scene.ctl.focus_id == "ranger", "focus unchanged by the round trip")
	_drop(scene)
	return true


func test_scene_cancel_restores_focus() -> bool:
	var scene = _scene()
	scene.load_scenario("Neli valmis")
	var w = scene.world
	var before: Dictionary = w.snapshot()
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	check(scene.ctl.focus_id == "anyo", "Anyo focused")
	tap_pad(scene, JOY_BUTTON_X)
	check(scene.ctl.dialog_id == "anyo" and scene._dialog.visible, "DEMO talk opens Anyo's dialog")
	check(scene.ctl.button_enabled(), "button enabled: items in the bag, room after payment")
	tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	check(scene.ctl.focus_id == "anyo", "D-pad inside the dialog does not move the journal focus")
	tap_pad(scene, JOY_BUTTON_B)
	check(scene.ctl.dialog_id == "" and not scene._dialog.visible, "B closes the dialog")
	check(scene.ctl.journal_open and scene.ctl.focus_id == "anyo", "back in the journal on Anyo")
	check(w.complete_calls == 0 and same(w.snapshot(), before), "cancel pays nothing")
	tap_key(scene, KEY_T)
	tap_key(scene, KEY_ESCAPE)
	check(scene.ctl.dialog_id == "" and scene.ctl.focus_id == "anyo", "T then Esc: same result on keyboard")
	tap_key(scene, KEY_T)
	tap_key(scene, KEY_BACKSPACE)
	check(scene.ctl.dialog_id == "" and scene.ctl.focus_id == "anyo", "Backspace also cancels")
	# Codex's PC path: up from Diego, A, B, reopen with J.
	tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_DPAD_UP)
	check(scene.ctl.focus_id == "anyo", "up from Diego reaches Anyo")
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_B)
	check(not scene.ctl.journal_open, "B closes the journal")
	tap_key(scene, KEY_J)
	check(scene.ctl.journal_open and scene.ctl.focus_id == "anyo", "J reopens on Anyo")
	check(w.complete_calls == 0 and same(w.snapshot(), before), "the whole path pays nothing")
	_drop(scene)
	return true


func test_scene_hand_in_once_per_press() -> bool:
	var scene = _scene()
	scene.load_scenario("Neli valmis")
	var w = scene.world
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_X)
	scene.handle_event(_button(JOY_BUTTON_A))
	check(w.complete_calls == 1 and w.payments == 1, "one A press, one trade")
	check(w.xp == 35, "+35 XP")
	check(int(w.bag.get("crystal", 0)) == 1 and int(w.bag.get("star", 0)) == 4 and int(w.bag.get("magicFlower", 0)) == 3, "two crystals paid, both rewards in")
	check(scene.ctl.message == "AITÄH, SIMM! SA OLED TORE SÕBER.", "thanks line")
	check(scene._dialog_text.text.contains("ANDSIN SULLE: Tähemetall ×4, Võlulill ×3"), "dialog keeps the receipt")
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A))
	check(w.complete_calls == 1, "held A is not a second press")
	scene.handle_event(_button(JOY_BUTTON_A, false))
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A, false))
	check(w.complete_calls == 1 and w.payments == 1, "A on a finished trade does not call complete")
	check(scene.ctl.message == "HEAD SEIKLEMIST!", "finished trade says goodbye")
	scene.handle_event(_key(KEY_ENTER))
	scene.handle_event(_key(KEY_ENTER, true, true))
	scene.handle_event(_key(KEY_ENTER, false))
	tap_key(scene, KEY_SPACE)
	check(w.payments == 1 and w.xp == 35, "Enter, echo and Space pay nothing more")
	check(not w.complete("anyo") and w.payments == 1 and w.xp == 35, "a direct repeat call is refused too")
	tap_pad(scene, JOY_BUTTON_B)
	check(scene.ctl.focus_id == "anyo", "focus restored to Anyo")
	check(row_text(scene.ctl.records, "anyo") == "ANYO · TEHTUD · ANDIS: Tähemetall ×4, Võlulill ×3", "row %s" % row_text(scene.ctl.records, "anyo"))
	check(scene.ctl.summary()["ready"] == 3, "three still ready")
	_drop(scene)
	return true


func test_scene_space_blocked_then_room() -> bool:
	var scene = _scene()
	scene.load_scenario("Anyo 340/3")
	var w = scene.world
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_X)
	check(scene.ctl.button_enabled(), "button enabled as in browser 0.6: items are in the bag")
	var before: Dictionary = w.snapshot()
	tap_pad(scene, JOY_BUTTON_A)
	check(w.complete_calls == 1 and w.payments == 0, "the game is asked once and refuses")
	check(same(w.snapshot(), before), "refusal pays nothing")
	check(scene.ctl.message == "KOTT ON TÄIS. TASU JAOKS TEE VEEL 2 KOHTA VABAKS.", "message %s" % scene.ctl.message)
	check(scene._dialog_result.text == "KOTT ON TÄIS. TASU JAOKS TEE VEEL 2 KOHTA VABAKS.", "dialog line under the button")
	tap_pad(scene, JOY_BUTTON_RIGHT_SHOULDER)
	check(int(w.chest.get("stone", 0)) == 20 and scene.ctl.dialog_id == "anyo", "DEMO RB moves 20 stone, dialog stays open")
	check(scene._dialog_result.text == "KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS.", "one slot short now")
	tap_pad(scene, JOY_BUTTON_A)
	check(w.payments == 0, "still refused")
	tap_key(scene, KEY_F)
	check(scene._dialog_result.text == "" and scene.ctl.dialog()["state"] == Journal.READY, "ready after 40 stone moved")
	tap_pad(scene, JOY_BUTTON_A)
	check(w.payments == 1 and w.completed.has("anyo"), "trade goes through once")
	tap_pad(scene, JOY_BUTTON_B)
	tap_pad(scene, JOY_BUTTON_B)
	check(not scene.ctl.journal_open and scene._tracker.visible, "journal closed, tracker shown")
	check(scene.ctl.summary()["tracker"] == "", "nothing left to hand in: tracker text empty")
	check(scene._tracker.text.begins_with("Seikluspäevik"), "HUD falls back to the journal name")
	_drop(scene)
	return true


func test_interrupted_completion() -> bool:
	var w = world_for("Anyo 320/2")
	var before: Dictionary = w.snapshot()
	check(not w.complete("anyo", true), "interrupted trade returns false")
	check(same(w.snapshot(), before) and w.payments == 0 and w.xp == 0, "interrupted trade keeps nothing")
	check(Journal.state_of(Journal.find(w.records("et"), "anyo")) == Journal.READY, "Anyo still ready")
	check(w.complete("anyo") and w.payments == 1 and w.xp == 35, "next attempt goes through once")
	check(not w.complete("anyo") and w.payments == 1, "and only once")
	for name in Scenarios.ORDER:
		for id in Journal.ORDER:
			var w2 = world_for(name)
			var b: Dictionary = w2.snapshot()
			w2.complete(id, true)
			check(same(w2.snapshot(), b), "%s %s: interruption never leaves a partial trade" % [name, id])
	return true


func test_bag_changes_while_dialog_open() -> bool:
	var scene = _scene()
	scene.load_scenario("Anyo 320/2")
	var w = scene.world
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_X)
	check(scene.ctl.dialog()["state"] == Journal.READY, "ready when the dialog opens")
	w.move_to_chest("crystal", 1)
	tap_pad(scene, JOY_BUTTON_A)
	check(w.complete_calls == 0 and w.payments == 0, "a crystal left the bag: A rechecks and does not call complete")
	check(scene.ctl.message == "TOO VEEL: Kristall ×1", "message %s" % scene.ctl.message)
	tap_pad(scene, JOY_BUTTON_Y)
	check(int(w.bag.get("crystal", 0)) == 2, "DEMO Y gathers the missing crystal")
	tap_pad(scene, JOY_BUTTON_LEFT_SHOULDER)
	check(int(w.bag.get("stone", 0)) == 340, "DEMO LB finds 20 stone")
	check(scene.ctl.dialog()["state"] == Journal.SPACE_BLOCKED, "now the reward does not fit")
	tap_pad(scene, JOY_BUTTON_A)
	check(w.payments == 0 and scene.ctl.message == "KOTT ON TÄIS. TASU JAOKS TEE VEEL 1 KOHT VABAKS.", "refused with the slot count")
	tap_pad(scene, JOY_BUTTON_RIGHT_SHOULDER)
	tap_pad(scene, JOY_BUTTON_A)
	check(w.payments == 1 and w.xp == 35, "room made, one trade")
	_drop(scene)
	return true


func test_reload_from_snapshots() -> bool:
	var w = world_for("Anyo 320/2")
	var before: Dictionary = w.snapshot()
	check(w.complete("anyo"), "trade")
	var after: Dictionary = w.snapshot()
	w.restore(after)
	check(not w.complete("anyo") and w.payments == 1 and w.xp == 35, "reload after the trade: no second payment")
	w.restore(before)
	check(Journal.state_of(Journal.find(w.records("et"), "anyo")) == Journal.READY, "reload from before the trade: ready again")
	check(w.complete("anyo"), "trade once more from the earlier checkpoint")
	check(same(w.snapshot(), after), "same result as the first time")
	var w2 = MockWorld.new()
	w2.restore(after)
	check(not w2.complete("anyo") and w2.payments == 0 and w2.xp == 35, "new session from the saved snapshot: refused")
	w2.move_to_chest("stone", 20)
	check(w2.add("crystal", 2), "room for two new crystals")
	check(not w2.complete("anyo") and w2.xp == 35 and int(w2.bag["crystal"]) == 2, "even with two new crystals the saved flag refuses")
	check(row_text(w2.records("et"), "anyo") == "ANYO · TEHTUD · ANDIS: Tähemetall ×4, Võlulill ×3", "reloaded journal shows the history")
	var scene = _scene()
	scene.load_scenario("Neli valmis")
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	var snap: Dictionary = scene.world.snapshot()
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_B)
	var saved: Dictionary = scene.world.snapshot()
	scene.world.restore(snap)
	scene.ctl.refresh()
	check(scene.ctl.focus_id == "anyo" and Journal.state_of(Journal.find(scene.ctl.records, "anyo")) == Journal.READY, "scene reload keeps focus, Anyo ready again")
	scene.world.restore(saved)
	scene.ctl.refresh()
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	check(scene.world.payments == 1 and scene.world.xp == 35, "after reloading the saved state A pays nothing")
	_drop(scene)
	return true


func test_completed_history_after_spending() -> bool:
	var w = world_for("Anyo tehtud")
	check(not w.bag.has("star") and not w.bag.has("magicFlower"), "the reward is not in the bag")
	var records: Array = w.records("et")
	check(row_text(records, "anyo") == "ANYO · TEHTUD · ANDIS: Tähemetall ×4, Võlulill ×3", "Estonian history row")
	check(row_text(w.records("en"), "anyo", "en") == "ANYO · DONE · GAVE: Star metal ×4, Magic flower ×3", "English history row")
	var d := detail(records, "anyo")
	check(d["reward_title"] == "ANDIS: " and d["action"] == "ANDIS: Tähemetall ×4, Võlulill ×3", "details keep the reward as history")
	check(d["lines"].is_empty() and d["remaining"].is_empty(), "no request counts for a finished trade")
	var w2 = world_for("Neli valmis")
	check(w2.complete("anyo"), "trade in a live bag")
	w2.take("star", 4)
	w2.take("magicFlower", 3)
	check(row_text(w2.records("et"), "anyo") == "ANYO · TEHTUD · ANDIS: Tähemetall ×4, Võlulill ×3", "history stays after spending in the same session")
	w.add("crystal", 2)
	var again: Array = w.records("et")
	check(Journal.find(again, "anyo")["offer_ok"] and Journal.state_of(Journal.find(again, "anyo")) == Journal.COMPLETED, "new crystals do not reopen the trade")
	check(not w.complete("anyo") and w.xp == 35 and int(w.bag.get("crystal", 0)) == 2, "no second trade, crystals kept")
	return true


func test_empty_and_full_bags() -> bool:
	var w = world_for("Tühi")
	var records: Array = w.records("et")
	var s := Journal.summary(records, "et")
	check(s["missing"] == 6 and s["tracker"] == "", "empty bag: all missing, no tracker")
	check(s["header"] == "VALMIS ANDMA: 0 · KOTT ON TÄIS: 0 · TEHTUD: 0/6", "header %s" % s["header"])
	var d := detail(records, "ranger")
	check(d["target"] == "Porgand 0/3" and d["action"] == "TOO VEEL: Porgand ×3" and d["remaining_total"] == 3, "Leina needs three carrots")
	check(d["reward_text"] == "Maitsetaim ×4, Puit ×8", "Leina's reward")
	for id in Journal.ORDER:
		check(not w.complete(id), "%s refused on an empty bag" % id)
	check(w.payments == 0 and w.bag.is_empty(), "nothing paid")
	w.add("carrot", 1)
	d = detail(w.records("et"), "ranger")
	check(d["target"] == "Porgand 1/3" and d["action"] == "TOO VEEL: Porgand ×2", "one carrot: two to go")
	w.add("carrot", 6)
	check(row_text(w.records("et"), "ranger") == "LEINA · Porgand 3/3 · VALMIS ANDMA", "seven carrots still show 3/3")
	var full = world_for("Täis kott")
	check(MockWorld.used_slots(full.bag) == 20, "full bag: 20 of 20 slots")
	var fr: Array = full.records("et")
	var fs := Journal.summary(fr, "et")
	check(fs["ready"] == 0 and fs["space_blocked"] == 2 and same(fs["blocked_ids"], ["ranger", "anyo"]), "Leina and Anyo blocked")
	check(fs["tracker"] == "KOTT ON TÄIS: 2 · Seikluspäevik", "tracker %s" % fs["tracker"])
	var b: Dictionary = full.snapshot()
	check(not full.complete("ranger") and not full.complete("anyo") and same(full.snapshot(), b), "both refused, nothing paid")
	check(not full.add("stone", 1) or MockWorld.used_slots(full.bag) <= 20, "a full bag stays within 20 slots")
	return true


func test_trade_order_and_shared_space() -> bool:
	var a = world_for("Täis kott")
	a.move_to_chest("stone", 20)
	check(same(states(a.records("et")).values().filter(func(x): return x == "ready").size(), 2), "after 20 stone out, Leina and Anyo both ready")
	check(a.complete("ranger"), "Leina first")
	var ra: Array = a.records("et")
	check(Journal.state_of(Journal.find(ra, "anyo")) == Journal.SPACE_BLOCKED and int(Journal.find(ra, "anyo")["slots_short"]) == 1, "then Anyo is one slot short")
	var ba: Dictionary = a.snapshot()
	check(not a.complete("anyo") and same(a.snapshot(), ba), "Anyo refused without a partial payment")
	var b = world_for("Täis kott")
	b.move_to_chest("stone", 20)
	check(b.complete("anyo"), "Anyo first")
	var rb: Array = b.records("et")
	check(Journal.state_of(Journal.find(rb, "ranger")) == Journal.SPACE_BLOCKED and int(Journal.find(rb, "ranger")["slots_short"]) == 1, "then Leina is one slot short")
	b.move_to_chest("stone", 20)
	check(b.complete("ranger") and b.xp == 70, "room made, Leina too")
	return true


func test_salty_chain() -> bool:
	var w = world_for("Salty ahel")
	check(same(Journal.summary(w.records("et"), "et")["ready_ids"], ["trader"]), "three fish: only Salty ready")
	check(w.complete("trader"), "Salty")
	check(same(w.bag, {"iron": 3, "water": 5}), "iron and water in")
	var r1: Array = w.records("et")
	check(same(Journal.summary(r1, "et")["ready_ids"], ["miner"]), "Bronkings ready from Salty's iron")
	check(w.complete("miner"), "Bronkings")
	check(same(w.bag, {"iron": 1, "water": 5, "crystal": 2, "copper": 3}), "one iron left, crystals in")
	check(same(Journal.summary(w.records("et"), "et")["ready_ids"], ["anyo"]), "Anyo ready from Bronkings' crystals")
	check(w.complete("anyo"), "Anyo")
	check(not w.bag.has("crystal") and int(w.bag["star"]) == 4, "crystals used up")
	var s := Journal.summary(w.records("et"), "et")
	check(s["completed"] == 3 and s["ready"] == 0 and w.xp == 105, "three done, nothing ready, 105 XP")
	check(not w.complete("miner") and int(w.bag["iron"]) == 1, "the last iron cannot repeat Bronkings")
	return true


func test_scene_unseeded_path() -> bool:
	var scene = _scene()
	var w = scene.world
	check(scene.ctl.scenario == "Tühi" and w.bag.is_empty(), "demo starts on an empty bag")
	check(scene._help.text.contains("DEMO: X/T räägi"), "shortcuts are labelled DEMO")
	for i in 3:
		tap_pad(scene, JOY_BUTTON_Y)
	check(int(w.bag.get("carrot", 0)) == 3, "three DEMO gathers for Leina")
	check(row_text(scene.ctl.records, "ranger") == "LEINA · Porgand 3/3 · VALMIS ANDMA", "Leina ready")
	tap_pad(scene, JOY_BUTTON_Y)
	check(int(w.bag.get("carrot", 0)) == 3 and scene.ctl.message == "DEMO: LEINA ei vaja rohkem.", "no gathering past the request")
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_B)
	check(w.completed.has("ranger") and w.xp == 35, "Leina's trade")
	for i in 4:
		tap_key(scene, KEY_DOWN)
	tap_key(scene, KEY_G)
	tap_key(scene, KEY_G)
	tap_key(scene, KEY_T)
	tap_key(scene, KEY_ENTER)
	tap_key(scene, KEY_ESCAPE)
	check(w.completed.has("anyo") and w.xp == 70 and scene.ctl.focus_id == "anyo", "Anyo's trade on the keyboard")
	check(Journal.summary(scene.ctl.records, "et")["completed"] == 2, "two done")
	_drop(scene)
	return true


func test_no_new_save_fields_or_pins() -> bool:
	var scene = _scene()
	scene.load_scenario("Kõik kuus")
	var w = scene.world
	var keys_before: Array = w.snapshot().keys()
	keys_before.sort()
	check(same(keys_before, SNAPSHOT_KEYS), "fixture snapshot keys")
	for i in 3:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_X)
	tap_pad(scene, JOY_BUTTON_A)
	tap_pad(scene, JOY_BUTTON_B)
	tap_pad(scene, JOY_BUTTON_START)
	tap_pad(scene, JOY_BUTTON_B)
	tap_pad(scene, JOY_BUTTON_BACK)
	var keys_after: Array = w.snapshot().keys()
	keys_after.sort()
	check(same(keys_after, SNAPSHOT_KEYS), "journal use adds no snapshot field")
	check(same(w.completed, {"karjon": true}), "only the one-time flag of the friend paid")
	for r in scene.ctl.records:
		var k: Array = r.keys()
		k.sort()
		check(same(k, RECORD_KEYS), "%s record has only the documented fields" % r["id"])
	var all_keys := []
	for row in scene.ctl.rows():
		all_keys.append_array(row.keys())
	all_keys.append_array(scene.ctl.summary().keys())
	all_keys.append_array(scene.ctl.focused().keys())
	# DESIGN-005 Approach 2 would have saved trackedNpc; Codex asked for neither pins nor that.
	for k in all_keys:
		check(not str(k).contains("pin") and not ["tracked", "tracked_id", "trackedNpc", "selected_target"].has(str(k)), "no pin or tracked field: %s" % k)
	check(scene.ctl.focus_id == "karjon", "focus stayed on Karjon after the trade")
	_drop(scene)
	return true


func test_strings_et_en() -> bool:
	var w = world_for("Neli valmis")
	var en: Array = w.records("en")
	check(row_text(en, "ranger", "en") == "LEINA · Carrot 3/3 · READY TO HAND IN", "English ready row")
	check(row_text(en, "trader", "en") == "SALTY · Fish 0/3 · MISSING", "English missing row")
	var s := Journal.summary(en, "en")
	check(s["tracker"] == "READY TO HAND IN: 4 · Adventure journal", "English tracker")
	check(s["header"] == "READY TO HAND IN: 4 · BAG FULL: 0 · DONE: 0/6", "English header")
	var d := detail(en, "anyo", "en")
	check(d["role"] == "Wizard" and d["task"] == "BRING TWO CRYSTALS. YOUR REWARD IS STAR METAL AND MAGIC FLOWERS.", "English role and task")
	check(d["reward_title"] + d["reward_text"] == "REWARD: Star metal ×4, Magic flower ×3", "English reward")
	check(d["action"] == "READY TO HAND IN. GO AND SEE THEM.", "English ready line")
	var et_d := detail(w.records("et"), "trader")
	check(et_d["action"] == "TOO VEEL: Kala ×3" and et_d["follow_up"] == "IDAS OOTAB SÕBRALIK VAAL.", "Estonian missing line and follow-up")
	check(detail(en, "karjon", "en")["follow_up"] == "YOU NEED A PICKAXE AND TORCH FOR THE CAVE.", "English follow-up")
	var b340: Array = world_for("Anyo 340/3").records("en")
	check(row_text(b340, "anyo", "en") == "ANYO · Crystal 2/2 · BAG FULL · NEED 2 SLOTS", "English 340/3 row")
	check(detail(b340, "anyo", "en")["action"] == "BAG FULL. FREE 2 MORE SLOTS FOR THE REWARD.", "English 340/3 line")
	var b320: Array = world_for("Anyo 320/3").records("en")
	check(row_text(b320, "anyo", "en") == "ANYO · Crystal 2/2 · BAG FULL · NEED 1 SLOT", "English 320/3 row")
	check(detail(b320, "anyo", "en")["action"] == "BAG FULL. FREE 1 MORE SLOT FOR THE REWARD.", "English 320/3 line")
	check(Journal.text("xx", "ready") == "VALMIS ANDMA", "unknown language falls back to Estonian")
	for table in [Journal.TEXT, Controller.TEXT]:
		var ek: Array = table["et"].keys()
		var nk: Array = table["en"].keys()
		ek.sort()
		nk.sort()
		check(same(ek, nk), "Estonian and English have the same keys")
		for k in ek:
			check(table["et"][k].count("%d") == table["en"][k].count("%d") and table["et"][k].count("%s") == table["en"][k].count("%s"), "%s: same placeholders" % k)
	for f in MockWorld.FRIENDS:
		for item in f["request"].keys() + f["reward"].keys():
			check(MockWorld.ITEM_NAMES["et"].has(item) and MockWorld.ITEM_NAMES["en"].has(item), "%s has both names" % item)
	for path in ["res://journal.gd", "res://fixtures/mock_world.gd", "res://fixtures/scenarios.gd", "res://demo/journal_controller.gd", "res://demo/journal_demo.gd", "res://demo/demo_input.gd"]:
		var src := FileAccess.get_file_as_string(path)
		check(not src.contains(String.chr(0x2014)) and not src.contains(String.chr(0x2013)), "%s has no long dashes" % path)
	return true


func test_scene_held_navigation() -> bool:
	var scene = _scene()
	scene.load_scenario("Kõik kuus")
	var w = scene.world
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.39))
	check(scene.ctl.index() == 0, "stick below 0.40 does not move focus")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.41))
	check(scene.ctl.index() == 1, "stick past 0.40 moves once")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.7))
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.9))
	check(scene.ctl.index() == 1, "further stick motion is not a new step")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.1))
	check(scene._hold_dir == 0, "stick back under 0.40 ends the hold")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, -0.6))
	check(scene.ctl.index() == 0, "stick up moves once")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.0))

	var steps: int = scene.step_count
	scene.handle_event(_key(KEY_S))
	check(scene.step_count == steps + 1 and scene.ctl.focus_id == "miner", "held key steps at once")
	scene.tick(0.25)
	check(scene.step_count == steps + 1, "no repeat before 260 ms")
	scene.tick(0.02)
	check(scene.step_count == steps + 2 and scene.ctl.focus_id == "trader", "first repeat at 260 ms")
	scene.tick(0.085)
	check(scene.ctl.focus_id == "karjon", "next repeat after 85 ms")
	scene.handle_event(_key(KEY_S, true, true))
	check(scene.step_count == steps + 3, "key echo is not an extra step")
	scene.tick(0.085)
	scene.tick(0.085)
	check(scene.ctl.focus_id == "diego", "held down reaches Diego through Anyo")
	scene.tick(0.5)
	check(scene.ctl.focus_id == "diego", "held down stops at Diego")
	scene.handle_event(_key(KEY_S, false))
	var after_release: int = scene.step_count
	scene.tick(1.0)
	check(scene.step_count == after_release, "release stops repeats")
	scene.handle_event(_key(KEY_W))
	scene.tick(0.26)
	scene.handle_event(_key(KEY_W, false))
	check(scene.ctl.focus_id == "karjon", "held up steps back two")
	tap_key(scene, KEY_T)
	scene.handle_event(_key(KEY_UP))
	scene.tick(1.0)
	scene.handle_event(_key(KEY_UP, false))
	check(scene.ctl.focus_id == "karjon" and scene.ctl.dialog_id == "karjon", "held up inside the dialog moves nothing")
	tap_key(scene, KEY_ESCAPE)
	check(w.complete_calls == 0, "held navigation never pays")
	_drop(scene)
	return true


func test_scene_held_buttons_act_once() -> bool:
	var scene = _scene()
	scene.load_scenario("Anyo 340/3")
	var w = scene.world
	for i in 4:
		tap_pad(scene, JOY_BUTTON_DPAD_DOWN)
	tap_pad(scene, JOY_BUTTON_X)
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A))
	scene.handle_event(_button(JOY_BUTTON_A))
	check(w.complete_calls == 1, "held A on a refused trade asks the game once")
	scene.handle_event(_button(JOY_BUTTON_A, false))
	scene.handle_event(_key(KEY_ENTER))
	scene.handle_event(_key(KEY_ENTER, true, true))
	scene.handle_event(_key(KEY_ENTER, true, true))
	scene.handle_event(_key(KEY_ENTER, false))
	check(w.complete_calls == 2 and w.payments == 0, "Enter with key repeat asks once more")
	tap_pad(scene, JOY_BUTTON_B)
	scene.load_scenario("Tühi")
	check(scene.ctl.focus_id == "anyo", "still on Anyo")
	scene.handle_event(_button(JOY_BUTTON_Y))
	scene.handle_event(_button(JOY_BUTTON_Y))
	scene.handle_event(_button(JOY_BUTTON_Y, false))
	check(int(w.bag.get("crystal", 0)) == 1, "held DEMO Y gathers once")
	scene.handle_event(_key(KEY_J))
	scene.handle_event(_key(KEY_J, true, true))
	scene.handle_event(_key(KEY_J, true, true))
	scene.handle_event(_key(KEY_J, false))
	check(not scene.ctl.journal_open, "J with key repeat closes the journal once")
	scene.handle_event(_button(JOY_BUTTON_BACK))
	scene.handle_event(_button(JOY_BUTTON_BACK))
	scene.handle_event(_button(JOY_BUTTON_BACK, false))
	check(scene.ctl.journal_open and scene.ctl.focus_id == "anyo", "held View opens it once, on Anyo")
	_drop(scene)
	return true


func test_scene_mouse_selects_only() -> bool:
	var scene = _scene()
	scene.load_scenario("Kõik kuus")
	var w = scene.world
	var before: Dictionary = w.snapshot()
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	scene._on_row_input(click, "anyo")
	check(scene.ctl.focus_id == "anyo", "left click selects Anyo")
	var right := InputEventMouseButton.new()
	right.button_index = MOUSE_BUTTON_RIGHT
	right.pressed = true
	scene._on_row_input(right, "diego")
	check(scene.ctl.focus_id == "anyo", "right click does nothing")
	tap_pad(scene, JOY_BUTTON_X)
	scene._on_row_input(click, "ranger")
	check(scene.ctl.focus_id == "anyo", "clicking a row behind the dialog does nothing")
	tap_pad(scene, JOY_BUTTON_B)
	scene._on_row_input(click, "ranger")
	scene._on_row_input(click, "ranger")
	check(scene.ctl.focus_id == "ranger", "double click only selects")
	check(w.complete_calls == 0 and same(w.snapshot(), before), "mouse never pays")
	_drop(scene)
	return true
