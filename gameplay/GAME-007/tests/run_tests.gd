extends SceneTree
## GAME-007 headless tests. From gameplay/GAME-007 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.
##
## fixtures/browser_saves.json comes from browser 0.6's own code run in Node 22
## (fixtures/browser_saves.mjs). fixtures/title_route.json comes from browser 0.6
## played in headless Chromium by a synthetic pad (fixtures/title_route.cjs); each
## run lists the inputs it sent, so the replay below feeds the same inputs.

const SaveRules := preload("res://save_rules.gd")
const TitleScreen := preload("res://title_rules.gd")
const RealTerrain := preload("res://fixtures/real_terrain.gd")
const Options := preload("res://options_rules.gd")
const Hud := preload("res://hud_rules.gd")
const InputRules := preload("res://input_rules.gd")
const I18n := preload("res://i18n_rules.gd")
const A11y := preload("res://a11y_rules.gd")
const Gap := preload("res://gap_rules.gd")
const Play := preload("res://play_rules.gd")

const TESTS := [
	"test_golden_present",
	"test_sources_unchanged",
	"test_tables_match_browser",
	"test_load_cases_match_browser",
	"test_dry_test_matches_browser",
	"test_guard_findings",
	"test_migration_findings",
	"test_animal_doubles_by_version",
	"test_corrupt_save_stops_the_title",
	"test_new_game_save_matches_browser",
	"test_save_reloads",
	"test_title_cases_match_browser",
	"test_title_route_by_pad",
	"test_held_a_needs_a_new_press",
	"test_menu_moves_left_and_right_only",
	"test_options_golden_present",
	"test_options_sources_unchanged",
	"test_options_constants_exact",
	"test_options_texts_match_browser",
	"test_language_load_and_set",
	"test_zoom_load_matches_browser",
	"test_zoom_text_matches_js",
	"test_zoom_sequences_match_browser",
	"test_key_cases_match_browser",
	"test_pad_cases_match_browser",
	"test_dpad_repeat_matches_browser",
	"test_pad_zoom_logs_match_browser",
	"test_menu_moves_match_browser",
	"test_menu_actions_match_browser",
	"test_change_language_matches_browser",
	"test_sound_and_fullscreen_match_browser",
	"test_options_route_replay",
	"test_hud_golden_present",
	"test_hud_sources_unchanged",
	"test_hud_texts_match_browser",
	"test_max_health_matches_browser",
	"test_hud_cases_match_browser",
	"test_hud_findings",
	"test_refresh_cases_match_browser",
	"test_tool_cycle_matches_browser",
	"test_tool_select_matches_browser",
	"test_toast_countdowns_match_browser",
	"test_toast_findings",
	"test_controller_line_matches_browser",
	"test_tracker_writes_match_browser",
	"test_hud_route_present",
	"test_hud_route_replay",
	"test_hud_route_findings",
	"test_input_golden_present",
	"test_input_sources_unchanged",
	"test_modifier_cases_match_browser",
	"test_menu_key_cases_match_browser",
	"test_menu_pad_cases_match_browser",
	"test_keyup_and_focus_match_browser",
	"test_camera_cases_match_browser",
	"test_rotate_vector_matches_browser",
	"test_pointer_world_matches_browser",
	"test_pointer_move_matches_browser",
	"test_pointer_buttons_match_browser",
	"test_menu_pointer_matches_browser",
	"test_input_texts_match_browser",
	"test_input_findings",
	"test_input_route_present",
	"test_input_route_pointer",
	"test_input_route_camera",
	"test_input_route_keys_and_buttons",
	"test_input_route_chest_and_whale",
	"test_i18n_golden_present",
	"test_i18n_sources_unchanged",
	"test_table_and_order_match_browser",
	"test_tr_cases_match_browser",
	"test_game_texts_match_browser",
	"test_data_texts_match_browser",
	"test_localized_data_matches_browser",
	"test_i18n_language_and_cache",
	"test_i18n_findings",
	"test_a11y_route_present",
	"test_a11y_static_copy",
	"test_a11y_menus",
	"test_a11y_focus_and_motion",
	"test_a11y_fuel_text",
	"test_gap_rules_made_up",
	"test_gap_ledger_present",
	"test_gap_ledger_matches_coverage",
	"test_gap_menu_branches_unreachable",
	"test_menus_route_present",
	"test_menus_attributes",
	"test_menus_scroll_rule",
	"test_menus_findings",
	"test_scroll_route_present",
	"test_tr_calls",
	"test_stick_scroll_rule",
	"test_page_scroll_rule",
	"test_remembered_scroll",
	"test_play_route_present",
	"test_chest_moves",
	"test_regrowth_rule",
	"test_speed_potion_rule",
	"test_play_findings",
	"test_room_route_present",
	"test_room_drop_rule",
	"test_room_targets_rule",
	"test_room_pickup_rule",
	"test_room_lifetime_rule",
	"test_room_findings",
	"test_demo_scene_present",
	"test_demo_title_by_keys_and_pad",
	"test_demo_pause_and_options",
	"test_demo_hud_and_toasts",
	"test_demo_room_play",
	"test_demo_pointer_and_reload",
	"test_demo_ledger",
	"test_shore_route_present",
	"test_shore_tie_rule",
	"test_shore_scan_counts",
	"test_chest_pad_read_rule",
	"test_chest_pad_read_cases",
	"test_shore_chest_ledger",
]

## The 14 rabbits and deer that game.js:92-96 places by a seeded random walk are
## not in the module (start_animals([]) leaves them out); the browser has them
## whenever its animal list is the start list.
const RANDOM_ANIMALS := 14

var _checks := 0
var _failures := 0
var _current := ""
var golden: Dictionary
var route: Dictionary
var terrain
var golden2: Dictionary
var route2: Dictionary
var golden3: Dictionary
var route3: Dictionary
var golden4: Dictionary
var route4: Dictionary
var golden5: Dictionary
var route5: Dictionary
var ledger: Dictionary
var route7: Dictionary
var route8: Dictionary
var route9: Dictionary
var route10: Dictionary
var route12: Dictionary
var f64_numbers := 0
var f64_inexact := 0
var f64_module_misreads := 0
var f64_missing := 0


## Counts the errors Godot logs (script errors and push_error), so that a demo
## test fails when the scene logs one, even where the test goes on.
class ErrorCount extends Logger:
	var errors := 0
	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _script_backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			errors += 1
	func _log_message(_message: String, _error: bool) -> void:
		pass

var _errors := ErrorCount.new()


func _initialize() -> void:
	OS.add_logger(_errors)
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	golden = _load("res://fixtures/browser_saves.json")
	route = _load("res://fixtures/title_route.json")
	terrain = RealTerrain.new()
	golden2 = _load_exact("res://fixtures/browser_options.json")
	route2 = _load_exact("res://fixtures/options_route.json")
	golden3 = _load_exact("res://fixtures/browser_hud.json")
	route3 = _load_exact("res://fixtures/hud_route.json")
	golden4 = _load_exact("res://fixtures/browser_input.json")
	route4 = _load_exact("res://fixtures/input_route.json")
	golden5 = _load("res://fixtures/browser_i18n.json")
	route5 = _load("res://fixtures/a11y_route.json")
	ledger = _load("res://fixtures/gap_ledger.json")
	route7 = _load("res://fixtures/menus_route.json")
	route8 = _load("res://fixtures/scroll_route.json")
	route9 = _load("res://fixtures/play_route.json")
	route10 = _load("res://fixtures/room_route.json")
	route12 = _load("res://fixtures/shore_chest_route.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var logged := _errors.errors
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		if t.begins_with("test_demo_"):
			check(_errors.errors == logged, "no error was logged while the demo ran (%d)" % (_errors.errors - logged))
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-007: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func _load(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return {}
	var d = JSON.parse_string(f.get_as_text())
	return d if d is Dictionary else {}


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		if _failures < 80:
			printerr("  FAIL %s: %s" % [_current, what])


# ---------- Comparing JSON values ----------

static func _is_number(v) -> bool:
	return typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT


## Deep equality for JSON values: 6 and 6.0 are the same number, key order does
## not matter. Returns "" when equal, else the path of the first difference.
static func diff(a, b, path := "") -> String:
	if _is_number(a) and _is_number(b):
		return "" if float(a) == float(b) else "%s: %s against %s" % [path, a, b]
	if typeof(a) != typeof(b):
		return "%s: %s against %s" % [path, JSON.stringify(a), JSON.stringify(b)]
	if a is Dictionary:
		for k in a:
			if not b.has(k):
				return "%s.%s: only in the module" % [path, k]
		for k in b:
			if not a.has(k):
				return "%s.%s: only in the browser" % [path, k]
			var d := diff(a[k], b[k], "%s.%s" % [path, k])
			if d != "":
				return d
		return ""
	if a is Array:
		if a.size() != b.size():
			return "%s: %d items against %d" % [path, a.size(), b.size()]
		for i in a.size():
			var d := diff(a[i], b[i], "%s[%d]" % [path, i])
			if d != "":
				return d
		return ""
	return "" if a == b else "%s: %s against %s" % [path, a, b]


func same(a, b, what: String) -> void:
	var d := diff(a, b)
	check(d == "", what + ("" if d == "" else " (" + d + ")"))


# ---------- Builders ----------

func fresh() -> Dictionary:
	return golden.fresh_state


func start_player() -> Dictionary:
	return golden.start_player


func load_case(id: String) -> Dictionary:
	for c in golden.load_cases:
		if c.id == id:
			return c
	return {}


func title_case(id: String, lang := "et") -> Dictionary:
	for c in golden.title_cases:
		if c.id == id and c.lang == lang:
			return c
	return {}


func load_raw(id: String) -> Dictionary:
	var c := load_case(id)
	return SaveRules.load_save(c.raw, fresh(), start_player(), terrain)


func screen(raw, lang := "et") -> TitleScreen:
	return TitleScreen.new(raw, lang, fresh(), start_player(), SaveRules.start_animals([]), terrain)


static func tuples(animals: Array) -> Array:
	var out := []
	for a in animals:
		out.append([a.type, a.x, a.y, a.get("hp")])
	return out


static func by_type(animals: Array) -> Dictionary:
	var out := {}
	for a in animals:
		out[a.type] = out.get(a.type, 0) + 1
	return out


static func ints(list: Array) -> Array:
	var out := []
	for v in list:
		out.append(int(v))
	return out


func apply(ts: TitleScreen, step: Array) -> void:
	match step[0]:
		"art":
			if step[1] == "load":
				ts.art_loaded()
			else:
				ts.art_failed()
		"pad":
			ts.pad_frame(ints(step[1]))
		"key":
			ts.key(step[1], step[2] if step.size() > 2 else null)
		"click":
			ts.click(step[1])


# ---------- Tests ----------

func test_golden_present() -> bool:
	check(golden.get("load_cases", []).size() == 110, "110 load cases recorded")
	check(golden.get("dry_test", {}).get("cases", []).size() == 100, "100 dry-and-flat cases recorded")
	check(golden.get("title_cases", []).size() == 34, "34 title cases recorded (17 in each language)")
	check(golden.get("home_candidates", []).size() == 75, "75 home candidates recorded")
	check(golden.get("old_builds", []).size() == 5, "5 old builds recorded (save versions 1 to 5)")
	check(golden.get("base_saves", {}).size() == 6, "a new-game save of each version 1 to 6")
	for k in ["game_js_sha256", "model_js_sha256", "i18n_js_sha256", "index_html_sha256"]:
		check(str(golden.get("sources", {}).get(k, "")).length() == 64, k + " recorded")
	check(route.get("runs", []).size() == 14, "14 browser runs recorded")
	check(str(route.get("chromium", "")).begins_with("158."), "the browser runs name Chromium 158 (%s)" % route.get("chromium"))
	for k in golden.get("sources", {}):
		check(route.get("sources", {}).get(k) == golden.sources[k], "the browser runs read the same 0.6 file: " + k)
	check(route.get("sources", {}).get("browser_saves_json_sha256") == FileAccess.get_sha256("res://fixtures/browser_saves.json"),
		"the browser runs loaded their prepared saves from this browser_saves.json")
	var steps := 0
	for r in route.get("runs", []):
		steps += r.steps.size()
		check(r.inputs.size() > 0, r.id + ": inputs recorded")
	check(steps == 37, "37 recorded steps over the 14 runs (%d)" % steps)
	return true


func test_sources_unchanged() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	var files := {"game_js_sha256": "src/game.js", "model_js_sha256": "src/model.js", "i18n_js_sha256": "src/i18n.js",
		"index_html_sha256": "src/index.html"}
	for k in files:
		var path: String = root.path_join(files[k])
		check(FileAccess.file_exists(path), files[k] + " is present")
		check(FileAccess.get_sha256(path) == golden.sources[k], files[k] + " is the 0.6 file the fixtures read")
	var lines := FileAccess.get_file_as_string(root.path_join("src/game.js")).split("\n").size()
	check(golden.copied.size() == 41, "41 pieces of game.js copied into the Node run (%d)" % golden.copied.size())
	for name in golden.copied:
		var at: String = golden.copied[name]
		var span := at.trim_prefix("game.js:").split("-")
		check(at.begins_with("game.js:") and int(span[span.size() - 1]) <= lines, "copied piece %s names lines of game.js (%s)" % [name, at])
	return true


func test_tables_match_browser() -> bool:
	same(SaveRules.HOSTILE_TYPES, golden.hostile_types, "hostile types")
	same(SaveRules.CREATURE_HEALTH, golden.creature_health, "creature health")
	same(SaveRules.home_candidates(), golden.home_candidates, "home candidates in 0.6's order")
	check(SaveRules.SEA_X == int(golden.world.sea_x), "sea x 164")
	for lang in ["et", "en"]:
		for k in golden.texts[lang]:
			check(TitleScreen.TEXT[lang].get(k) == golden.texts[lang][k], "%s text %s" % [lang, k])
	var ts := screen(null)
	var v := ts.view()
	for k in golden.page:
		var mine: String = {"start": "start_text", "new_game": "new_text"}.get(k, k)
		same(v[mine], golden.page[k], "the page before the art loads: " + k)
	return true


func test_load_cases_match_browser() -> bool:
	var initial := SaveRules.start_animals([])
	for c in golden.load_cases:
		var got := SaveRules.load_save(c.raw, fresh(), start_player(), terrain)
		check(got.save_found == c.save_found, c.id + ": save found " + str(c.save_found))
		same(got.save_version, c.save_version, c.id + ": save version")
		var want: Dictionary = c.state.duplicate(true)
		if c.wildlife_as_saved:
			want["wildlife"] = JSON.parse_string(c.raw).state.wildlife
		same(got.state, want, c.id + ": state after the guard")
		var animals := SaveRules.animals_after_load(got.state, got.save_version, got.save_found, initial, terrain)
		same(tuples(animals), c.animals, c.id + ": animals")
		same(by_type(animals), c.animals_by_type, c.id + ": animals by type")
	return true


## A stand-in terrain: dry and flat everywhere except one wet or one raised point.
class OnePoint:
	extends RefCounted
	var kind := ""
	var point := []

	func _init(k: String, p: Array) -> void:
		kind = k
		point = p

	func water(x: float, y: float) -> bool:
		return kind == "wet" and x == float(point[0]) and y == float(point[1])

	func height_at(x: float, y: float) -> int:
		return 1 if kind == "high" and x == float(point[0]) and y == float(point[1]) else 0


func test_dry_test_matches_browser() -> bool:
	for c in golden.dry_test.cases:
		var skipped := not SaveRules.plot_dry_and_flat(OnePoint.new(c.kind, c.point), int(c.x), int(c.y))
		check(skipped == c.skipped, "plot (%d, %d), %s point at (%s, %s): skipped %s" % [c.x, c.y, c.kind, c.point[0], c.point[1], c.skipped])
	return true


func test_guard_findings() -> bool:
	for id in ["guard_no_save", "guard_empty_string", "guard_bad_json", "guard_json_null", "guard_json_array", "guard_no_state",
			"guard_no_inventory", "guard_inventory_zero", "guard_no_player", "guard_player_x_null", "guard_player_x_string"]:
		var got := load_raw(id)
		check(not got.save_found, id + ": refused")
		check(got.state.day == 1 and got.state.player.x == 992, id + ": the fresh state stays")
	for id in ["guard_inventory_empty", "guard_player_x_fraction"]:
		check(load_raw(id).save_found, id + ": accepted")
	check(load_raw("guard_version_missing").save_version == 1, "a save without a version is read as version 1")
	check(load_raw("guard_version_zero").save_version == 1, "version 0 is read as version 1")
	var seven := load_raw("guard_version_seven")
	check(seven.save_found and seven.save_version == 7 and seven.state.worldVersion == 6, "version 7 loads and runs no version step")
	check(load_raw("merge_camera_minus_one").state.camera == 3, "camera -1 becomes 3")
	check(load_raw("merge_camera_two_and_half").state.camera == 2.5, "camera 2.5 stays 2.5")
	check(load_raw("merge_following_null").state.alienFollowing == true, "alienFollowing null becomes true")
	check(load_raw("merge_following_false").state.alienFollowing == false, "alienFollowing false stays false")
	return true


func test_migration_findings() -> bool:
	var plot := load_raw("home_occupied_v5")
	check(plot.save_found and plot.state.home.x == 26 and plot.state.home.y == 40,
		"a fire on the v5 home plot moves home to (26, 40) (%s, %s)" % [plot.state.home.x, plot.state.home.y])
	check(not SaveRules.plot_dry_and_flat(terrain, 38, 35), "the first candidate (38, 35) is not dry and flat on the 0.6 map")
	var plot6 := load_raw("home_occupied_v6")
	check(plot6.state.home.x == 24 and plot6.state.home.y == 33, "a v6 home plot with a building stays at (24, 33)")
	var level1 := load_raw("home_occupied_level1_v5")
	check(level1.state.home.x == 24, "a built house (level 1) never moves")
	var all := load_raw("home_all_candidates_v5")
	check(all.state.home.x == 32 and all.state.home.y == 43, "every candidate occupied: home ends at (32, 43)")
	check(SaveRules.home_plot_occupied(all.state), "and that plot is still occupied")
	var boarded := load_raw("boat_boarded_v5")
	check(boarded.state.player.x == 5296 and boarded.state.player.y == 1616, "Simm on board in a v5 save goes to (5296, 1616)")
	var missing := load_raw("boat_missing_v5")
	check(missing.state.player.x == 5296, "Simm goes to the sea also when the boat is missing")
	var moored := load_raw("boat_moored_v5")
	var spots := []
	for b in moored.state.buildings:
		if b.type == "boat":
			spots.append([int(b.x), int(b.y)])
	same(spots, [[57, 39], [165, 50], [165, 50], [164, 61]], "moored boats at x 58 and 163 both move to (165, 50)")
	var moored6 := load_raw("boat_moored_v6")
	check(moored6.state.buildings.filter(func(b): return b.type == "boat" and b.x == 165).is_empty(), "v6 boats stay where they are")
	check(load_raw("cave_v1").state.caveKind == "forest", "a v1 save inside the cave gets caveKind forest")
	return true


func test_animal_doubles_by_version() -> bool:
	var initial := SaveRules.start_animals([])
	var want := {
		"checkpoint_v1": {"troll": 4, "polarBear": 2, "jaguar": 2, "fox": 6},
		"checkpoint_v2": {"troll": 4, "polarBear": 2, "jaguar": 2},
		"checkpoint_v3": {"troll": 4, "polarBear": 2, "jaguar": 2},
		"checkpoint_v4": {"troll": 2, "polarBear": 1, "jaguar": 1},
		"checkpoint_v5": {"troll": 2, "polarBear": 1, "jaguar": 1},
		"checkpoint_v6": {"troll": 2, "polarBear": 1, "jaguar": 1},
	}
	for id in want:
		var got := load_raw(id)
		var n := by_type(SaveRules.animals_after_load(got.state, got.save_version, got.save_found, initial, terrain))
		for k in want[id]:
			check(n.get(k, 0) == want[id][k], "%s: %s %d (%d)" % [id, k, want[id][k], n.get(k, 0)])
	return true


func test_corrupt_save_stops_the_title() -> bool:
	for id in ["corrupt_buildings_null_v1", "corrupt_buildings_null_v3", "corrupt_buildings_null_v5", "corrupt_buildings_null_v6"]:
		var c := load_case(id)
		var got := SaveRules.load_save(c.raw, fresh(), start_player(), terrain)
		check(not got.save_found and got.threw != "", id + ": the guard throws and reports no save")
		var ts := screen(c.raw)
		check(ts.script_stopped, id + ": the script stops at load")
		ts.art_loaded()
		ts.pad_frame([TitleScreen.PAD_A])
		ts.pad_frame([])
		ts.pad_frame([TitleScreen.PAD_Y])
		ts.pad_frame([])
		ts.key("Enter")
		ts.click("startButton")
		ts.click("newGameButton")
		var v := ts.view()
		check(not v.started and v.start_disabled and v.new_disabled, id + ": no way to start, both buttons stay off")
		check(v.load_status == TitleScreen.TEXT.et.load_status, id + ": the title stays on the waking text")
		check(ts.store == c.raw, id + ": the stored save is not touched")
	return true


func test_new_game_save_matches_browser() -> bool:
	var ts := screen(null)
	ts.art_loaded()
	ts.pad_frame([TitleScreen.PAD_Y])
	var written = JSON.parse_string(ts.store)
	var browser = JSON.parse_string(load_case("checkpoint_v6").raw)
	same(written, browser, "the module's new-game save is the 0.6 new-game save from Node")
	return true


func test_save_reloads() -> bool:
	var ts := screen(load_case("checkpoint_v5").raw)
	ts.art_loaded()
	check(ts.save_found and ts.view().start_text == TitleScreen.TEXT.et.continue, "a v5 save is found")
	ts.pad_frame([TitleScreen.PAD_Y])
	ts.pad_frame([])
	ts.pad_frame([TitleScreen.PAD_RIGHT])
	ts.pad_frame([])
	ts.pad_frame([TitleScreen.PAD_A])
	check(ts.started and not ts.save_found, "Y, right, A replaces it")
	var again := screen(ts.store)
	check(again.save_found and again.save_version == 6 and again.state.day == 1, "the new save loads as version 6, day 1")
	check(again.animals.size() == 17, "with the 17 start animals")
	return true


func test_title_cases_match_browser() -> bool:
	for c in golden.title_cases:
		var ts := screen(c.raw, c.lang)
		var what: String = "%s/%s" % [c.id, c.lang]
		check(c.frames.size() == c.steps.size() + 1, what + ": a frame before the steps and one after each")
		for i in c.frames.size():
			if i > 0:
				apply(ts, c.steps[i - 1])
			var frame: Dictionary = c.frames[i]
			var v := ts.view()
			for k in frame:
				if k == "label" or k == "log":
					continue
				same(v[k], frame[k], "%s, %s: %s" % [what, frame.label, k])
			same(ts.take_events(), frame.log, "%s, %s: what 0.6 does besides the screen" % [what, frame.label])
	return true


## The browser runs: the same inputs into the module, compared at every recorded step.
func test_title_route_by_pad() -> bool:
	for run in route.runs:
		var raw = null
		if run.save_from != null:
			raw = (title_case(run.save_from[1]) if run.save_from[0] == "title" else load_case(run.save_from[1])).raw
			check(raw != null, run.id + ": prepared save found in browser_saves.json")
		var ts := screen(raw, run.lang)
		var from_start: bool = not (ts.state.get("wildlife") is Array)
		var toast := ""
		var k := 0
		for input in run.inputs:
			match input[0]:
				"art":
					if input[1] == "load":
						ts.art_loaded()
					else:
						ts.art_failed()
				"pad":
					ts.pad_frame(ints(input[1]))
				"key":
					ts.key(input[1])
				"record":
					check(k < run.steps.size() and run.steps[k].label == input[1], "%s: step %d is %s" % [run.id, k, input[1]])
					if k < run.steps.size():
						compare_step(ts, run.steps[k], toast, from_start, "%s, %s" % [run.id, input[1]])
					k += 1
			for e in ts.take_events():
				if e[0] == "toast":
					toast = e[1]
				elif e[0] == "clear_npc_space":
					from_start = true
		check(k == run.steps.size(), "%s: all %d steps replayed" % [run.id, run.steps.size()])
	return true


func compare_step(ts: TitleScreen, step: Dictionary, toast: String, from_start: bool, what: String) -> void:
	var v := ts.view()
	if not step.game_script_ran:
		check(ts.script_stopped, what + ": the 0.6 script stopped at load")
		for key in ["start_text", "start_disabled", "new_disabled", "load_status", "overlay_hidden"]:
			same(v[key], step[key], what + ": " + key)
		check(step.new_text == v.new_text + "Y", what + ": new game button (with its Y hint)")
		check(ts.store.length() == int(step.stored_length), what + ": the stored save is untouched")
		return
	check(not ts.script_stopped, what + ": the script runs")
	for key in ["started", "paused", "save_found", "assets_ready", "start_text", "start_disabled", "new_disabled",
			"load_status", "intro", "overlay_hidden", "day", "x", "y", "wood", "stored"]:
		same(v[key], step[key], what + ": " + key)
	same(v.menu_kind, step.menu, what + ": menu")
	same(ts.save_version, step.save_version, what + ": save version")
	check(step.new_text == v.new_text + "Y", what + ": new game button (with its Y hint)")
	var focus = {"BODY": null, "game": "canvas"}.get(step.focus, step.focus)
	same(v.focus, focus, what + ": focus")
	if ts.paused:
		same(v.focus, step.pad_focused, what + ": the pad's highlighted button")
	same(toast, step.toast if step.toast != null else "", what + ": the toast (none yet is null in the browser)")
	var modal = null
	if v.modal_open:
		modal = {"eyebrow": v.modal_eyebrow, "title": v.modal_title, "buttons": v.modal_buttons}
	same(modal, step.modal, what + ": the question")
	if not ts.started:
		same(v.time, step.time, what + ": time (the clock runs once the game starts)")
	var home: Dictionary = ts.state.home
	same([home.level, home.x, home.y], [step.home.level, step.home.x, step.home.y], what + ": home plot")
	same(ts.state.get("boatId"), step.boat_id, what + ": boat on board")
	var boats := []
	for b in ts.state.buildings:
		if b is Dictionary and b.get("type") == "boat":
			boats.append([b.x, b.y])
	same(boats, step.boats, what + ": boats")
	check(SaveRules.js_truthy(ts.state.get("inCave")) == step.in_cave, what + ": in the cave")
	same(ts.state.get("caveKind"), step.cave_kind, what + ": cave kind")
	var extra := RANDOM_ANIMALS if from_start else 0
	check(ts.animals.size() + extra == int(step.animals), what + ": %d animals (%d + %d random)" % [step.animals, ts.animals.size(), extra])
	var mine := by_type(ts.animals)
	var theirs: Dictionary = step.animals_by_type
	var types := {}
	for t in mine:
		types[t] = true
	for t in theirs:
		types[t] = true
	for t in types:
		if t == "rabbit" or t == "deer":
			continue
		check(mine.get(t, 0) == int(theirs.get(t, 0)), "%s: %s %s against %s" % [what, t, mine.get(t, 0), theirs.get(t, 0)])
	var rd_mine: int = mine.get("rabbit", 0) + mine.get("deer", 0)
	var rd_theirs: int = int(theirs.get("rabbit", 0)) + int(theirs.get("deer", 0))
	check(rd_mine + extra == rd_theirs, "%s: rabbits and deer %d + %d against %d" % [what, rd_mine, extra, rd_theirs])


func test_held_a_needs_a_new_press() -> bool:
	var ts := screen(null)
	ts.pad_frame([TitleScreen.PAD_A])
	ts.art_loaded()
	ts.pad_frame([TitleScreen.PAD_A])
	ts.pad_frame([TitleScreen.PAD_A])
	check(not ts.started, "A held through loading does not start")
	ts.pad_frame([])
	ts.pad_frame([TitleScreen.PAD_A])
	check(ts.started, "a new press starts")
	return true


func test_menu_moves_left_and_right_only() -> bool:
	var ts := screen(title_case("save_pad_a").raw)
	ts.art_loaded()
	ts.pad_frame([TitleScreen.PAD_Y])
	ts.pad_frame([])
	check(ts.focus == "cancelNewGame", "the question opens on keep")
	for b in [TitleScreen.PAD_DOWN, TitleScreen.PAD_UP]:
		ts.pad_frame([b])
		ts.pad_frame([])
	check(ts.focus == "cancelNewGame", "up and down do nothing")
	ts.pad_frame([TitleScreen.PAD_RIGHT])
	ts.pad_frame([])
	ts.pad_frame([TitleScreen.PAD_RIGHT])
	ts.pad_frame([])
	check(ts.focus == "confirmNewGame", "right reaches replace and stops there")
	ts.key("ArrowLeft")
	check(ts.focus == "cancelNewGame", "the left arrow goes back to keep")
	ts.key("Escape")
	check(not ts.paused and ts.save_found and ts.state.day == 4, "Escape keeps the save")
	return true


# ======================================================================
# Second slice: the pause menu, the language, zoom, sound, fullscreen and
# help (options_rules.gd). fixtures/browser_options.json comes from 0.6's own
# functions run in Node 22 (fixtures/browser_options.mjs); fixtures/
# options_route.json from browser 0.6 played in headless Chromium by a
# synthetic pad, the keyboard and clicks (fixtures/options_route.cjs).
# ======================================================================

## Godot reads some 16- and 17-digit numbers one bit off, and two different
## JavaScript numbers can read as the same Godot number. So every number in the
## two files with a fraction or an exponent is taken out of the text before
## Godot parses it and read back through the file's f64 table (the 64-bit
## pattern Node wrote for that exact text).
func _load_exact(path: String) -> Dictionary:
	var text := FileAccess.get_file_as_string(path)
	var first = JSON.parse_string(text)
	if not (first is Dictionary):
		return {}
	var table: Dictionary = first.get("f64", {})
	var parts := PackedStringArray()
	var n := text.length()
	var i := 0
	var start := 0
	var in_string := false
	while i < n:
		var c := text.unicode_at(i)
		if in_string:
			if c == 92:
				i += 2
				continue
			if c == 34:
				in_string = false
			i += 1
			continue
		if c == 34:
			in_string = true
			i += 1
			continue
		if c == 45 or (c >= 48 and c <= 57):
			var j := i
			var fraction := false
			while j < n:
				var d := text.unicode_at(j)
				if (d >= 48 and d <= 57) or d == 45 or d == 43:
					j += 1
				elif d == 46 or d == 101 or d == 69:
					fraction = true
					j += 1
				else:
					break
			if fraction:
				parts.append(text.substr(start, i - start))
				parts.append("\"#f64#" + text.substr(i, j - i) + "\"")
				start = j
			i = j
			continue
		i += 1
	parts.append(text.substr(start))
	var d = JSON.parse_string("".join(parts))
	if not (d is Dictionary):
		return {}
	d.erase("f64")
	return _unmark(d, table)


func _unmark(v, table: Dictionary):
	if v is String and v.begins_with("#f64#"):
		var token: String = v.substr(5)
		if not table.has(token):
			f64_missing += 1
			return Options.js_number(token)
		var x: float = String(table[token]).hex_decode().decode_double(0)
		f64_numbers += 1
		if token.to_float() != x:
			f64_inexact += 1
		if Options.js_number(token) != x:
			f64_module_misreads += 1
		return x
	if v is Array:
		var out := []
		for e in v:
			out.append(_unmark(e, table))
		return out
	if v is Dictionary:
		var out := {}
		for k in v:
			out[k] = _unmark(v[k], table)
		return out
	return v


const STATES2 := {
	"title": {}, "playing": {"started": true},
	"pause": {"started": true, "paused": true, "menu_kind": "pause"},
	"help": {"started": true, "paused": true, "menu_kind": "help"},
	"bag": {"started": true, "paused": true, "menu_kind": "bag"},
	"craft": {"started": true, "paused": true, "menu_kind": "craft"},
	"building": {"started": true, "build_type": "lamp"},
	"dead": {"started": true, "death": true},
	"not_ready": {"assets_ready": false},
}


## A page set up as browser_options.mjs sets up its runner: the flags given,
## no buttons in any menu, game actions only recorded.
func opt_page(flags: Dictionary) -> Options:
	var p := Options.new({}, 1280.0, 720.0)
	p.actions_run = false
	p.unmodelled_have_buttons = false
	for k in flags:
		p.set(k, flags[k])
	p.events.clear()
	return p


## The module's events as the Node run logs them: setZoom's write to storage is
## a 'store' entry there.
static func calls_of(p: Options, drop: Array) -> Array:
	var out := []
	for e in p.events:
		var c: Array = e
		if c[0] == "set_zoom":
			c = ["store", "simm-zoom", Options.js_number_text(e[1])]
		if not (c[0] in drop):
			out.append(c)
	return out


static func menu_or_null(p: Options):
	return p.menu_kind if p.menu_kind != "" else null


func test_options_golden_present() -> bool:
	check(f64_missing == 0, "every fraction in both files is in their f64 tables (%d missing)" % f64_missing)
	check(f64_numbers > 1000, "%d fractions read through the f64 tables" % f64_numbers)
	check(f64_inexact > 0, "the tables matter: Godot's own parse reads %d of them one bit off" % f64_inexact)
	check(f64_module_misreads == 0, "the module's Number() reads all %d exactly (%d wrong)" % [f64_numbers, f64_module_misreads])
	check(golden2.get("key_cases", []).size() == 351, "351 key cases recorded")
	check(golden2.get("pad_cases", []).size() == 189, "189 pad cases recorded")
	check(golden2.get("zoom_load", []).size() == 29, "29 stored zoom values recorded")
	check(golden2.get("pad_zoom_logs", []).size() == 6, "6 pad zoom logs recorded")
	for l in golden2.get("pad_zoom_logs", []):
		check(l.same_as_browser == true, "the Node run of 0.6's readPad gave the browser's zoom on its pad reads (%s)" % l.run)
	check(str(golden2.get("node", "")).begins_with("v22."), "the golden file names Node 22 (%s)" % golden2.get("node"))
	check(str(route2.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route2.get("chromium"))
	check(route2.get("runs", []).size() == 4, "4 browser runs recorded")
	var steps := 0
	for r in route2.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
	check(steps == 125, "125 recorded steps (%d)" % steps)
	check(golden2.get("route_json_sha256") == FileAccess.get_sha256("res://fixtures/options_route.json"),
		"the golden file read the button positions and pad reads of this options_route.json")
	return true


func test_options_sources_unchanged() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	for f in ["src/game.js", "src/i18n.js", "src/index.html", "src/audio.js"]:
		check(FileAccess.get_sha256(root.path_join(f)) == golden2.sources.get(f), f + " is the 0.6 file the golden file read")
		check(route2.sources.get(f) == golden2.sources.get(f), f + ": the browser runs read the same file")
	var lines := FileAccess.get_file_as_string(root.path_join("src/game.js")).split("\n").size()
	check(golden2.copied.size() == 26, "26 pieces of game.js copied into the Node run (%d)" % golden2.copied.size())
	for name in golden2.copied:
		var span: Array = golden2.copied[name]
		check(int(span[0]) >= 1 and int(span[1]) >= int(span[0]) and int(span[1]) <= lines, "copied piece %s names lines of game.js" % name)
	return true


func test_options_constants_exact() -> bool:
	var c: Dictionary = golden2.constants
	same([Options.ZOOM_MIN, Options.ZOOM_MAX, Options.ZOOM_DEFAULT, Options.ZOOM_STEP, Options.WHEEL_STEP, Options.STICK_RATE,
		Options.PAD_DT_MAX, Options.STICK_DEAD, Options.MENU_STICK, Options.MOVE_STICK, Options.AIM_STICK],
		[c.min, c.max, c.default, c.step, c.wheel, c.stick, c.dt_max, c.dead, c.menu_stick, c.move_stick, c.aim],
		"the module's constants are the same doubles as 0.6's literals")
	check(str(Options.VOLUME_DEFAULT) == golden2.page.volume_default, "the volume slider starts at 80")
	check(Options.zoom_text(Options.ZOOM_DEFAULT) == golden2.zoom_text_at_load, "85% at load")
	return true


func test_options_texts_match_browser() -> bool:
	var pairs := [["page_zoomOut", "hud_zoom_out"], ["page_zoomOut_label", "label_zoom_out"], ["page_zoomIn", "hud_zoom_in"],
		["page_zoomIn_label", "label_zoom_in"], ["page_audioButton", "audio_off"], ["page_volume_label", "label_volume"],
		["page_volume_text", "volume_text"], ["page_fullscreenButton", "hud_fullscreen"], ["page_helpButton", "hud_help"],
		["page_languageButton", "hud_language"], ["page_languageButton_label", "label_language"], ["page_pauseButton", "hud_pause"],
		["page_closeModal_label", "label_close"], ["page_controllerStatus", "status_keyboard"],
		["\u266b Heli sees", "audio_on"], ["\u266b Heli v\u00e4ljas", "audio_off"],
		["Brauser ei saanud heli k\u00e4ivitada.", "audio_failed"], ["Kasuta brauseri t\u00e4isekraani klahvi F11.", "fullscreen_failed"],
		["KLAVIATUUR + HIIR", "status_keyboard"], ["XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST", "status_pad"]]
	for lang in ["et", "en"]:
		var g: Dictionary = golden2.texts[lang]
		for pr in pairs:
			check(g.get(pr[0]) == Options.TEXT[lang][pr[1]], "%s %s: %s" % [lang, pr[1], Options.TEXT[lang][pr[1]]])
		check(g.page_zoomValue == "85%" and g.page_title_en == "English" and g.page_title_et == "Eesti", lang + ": zoom value and the title's language buttons")
		for kind in golden2.menus[lang]:
			var m: Dictionary = golden2.menus[lang][kind]
			var p := Options.new({}, 1280.0, 720.0)
			p.lang = lang
			p.started = true
			p.open_modal(kind)
			var v: Dictionary = p.view().modal
			check(v.hint == m.hint, "%s %s: the hint under the menu" % [lang, kind])
			if kind in ["pause", "language", "help"]:
				same([v.eyebrow, v.title, v.buttons, v.notes], [m.eyebrow, m.title, m.buttons, m.notes], "%s %s: heading, buttons and notes" % [lang, kind])
			elif kind == "newgame":
				same([v.eyebrow, v.title], [m.eyebrow, m.title], "%s newgame: heading" % lang)
		check(golden2.menus[lang].help.paragraphs == Options.TEXT[lang].help_notes, lang + ": the 9 help paragraphs")
	return true


func test_language_load_and_set() -> bool:
	for c in golden2.language_load:
		var p := Options.new({} if c.stored == null else {"simm-language": c.stored}, 1280.0, 720.0)
		if c.get("storage_throws", false):
			p.storage_throws = true
			p.load_page()
		check(p.lang == c.language, "stored %s reads as %s" % [JSON.stringify(c.stored), c.language])
	for c in golden2.set_language:
		var value = null if c.value is String and c.value == "(undefined)" else c.value
		var p := Options.new({}, 1280.0, 720.0)
		p.change_language(value)
		check(p.lang == c.language and p.stored.get("simm-language") == c.stored, "setLanguage(%s) gives %s and stores %s" % [JSON.stringify(c.value), c.language, c.stored])
	return true


func test_zoom_load_matches_browser() -> bool:
	for c in golden2.zoom_load:
		var p := Options.new({} if c.stored == null else {"simm-zoom": c.stored}, 1280.0, 720.0)
		if c.get("storage_throws", false):
			p.storage_throws = true
			p.load_page()
		check(p.zoom == c.zoom, "stored %s reads as zoom %s (module %s)" % [JSON.stringify(c.stored), c.zoom, p.zoom])
	var loads: Array = route2.runs[3].loads
	check(loads.size() == 7, "7 page loads with stored values in the browser")
	for l in loads:
		var p := Options.new({"simm-zoom": l.stored_zoom, "simm-language": l.stored_language}, 1280.0, 720.0)
		var v := p.view()
		var what := "browser load of %s and %s" % [JSON.stringify(l.stored_zoom), JSON.stringify(l.stored_language)]
		same([v.zoom, v.zoom_text, v.language, v.html_lang, v.start_text], [l.zoom, l.zoom_text, l.language, l.html_lang, l.start_text], what)
		same([v.viewport.width, v.viewport.height, v.viewport.zoom], [l.viewport.width, l.viewport.height, l.viewport.zoom], what + ": the view")
		same([p.stored["simm-zoom"], p.stored["simm-language"]], [l.after_zoom, l.after_language], what + ": a load writes nothing back")
	return true


func test_zoom_text_matches_js() -> bool:
	var pairs := 0
	for s in golden2.zoom_sequences:
		for st in s.steps:
			check(Options.js_number_text(st.zoom) == st.stored, "String(%s) is %s" % [st.stored, Options.js_number_text(st.zoom)])
			pairs += 1
	for run in route2.runs:
		for st in run.steps:
			check(Options.js_number_text(st.zoom) == st.canvas_zoom, "%s, %s: String(cameraZoom) is %s" % [run.id, st.label, st.canvas_zoom])
			if st.stored_zoom != null:
				check(Options.js_number(st.stored_zoom) == st.zoom, "%s, %s: the stored text reads back as the zoom" % [run.id, st.label])
			pairs += 1
	check(pairs == 36 + 125, "%d number texts compared with JavaScript's" % pairs)
	# Round trips over a seeded spread of doubles: the text reads back exactly.
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var bad := 0
	for i in 3000:
		var x := rng.randf_range(0.55, 1.5) + rng.randf() * 1e-9
		var text := Options.js_number_text(x)
		if Options.js_number(text) != x or text.replace(".", "").lstrip("0").length() > 17:
			bad += 1
	check(bad == 0, "3000 seeded doubles from 0.55 to 1.5 read back exactly from their text (%d wrong)" % bad)
	# JavaScript's own texts for the edges of its format (ECMAScript Number::toString).
	for c in [["1e+21", 1e21], ["0.000001", 0.000001], ["1e-7", 1e-7], ["123456789012345680000", 123456789012345680000.0], ["-0.5", -0.5],
			["5e-324", Options._from_bits(1)], ["1.7976931348623157e+308", Options._from_bits(0x7FEFFFFFFFFFFFFF)], ["0", 0.0]]:
		check(Options.js_number_text(c[1]) == c[0], "String gives %s (module %s)" % [c[0], Options.js_number_text(c[1])])
	return true


func test_zoom_sequences_match_browser() -> bool:
	for s in golden2.zoom_sequences:
		var p := opt_page({"started": true})
		for st in s.steps:
			var op: Array = st.op
			match op[0]:
				"in":
					p.click("#zoomIn")
				"out":
					p.click("#zoomOut")
				"reset":
					p.set_zoom(Options.ZOOM_DEFAULT)
				"set":
					p.set_zoom(op[1])
				"wheel":
					p.wheel(op[1])
			var v := p.view()
			same([v.zoom, v.zoom_text, p.stored.get("simm-zoom"), v.viewport.width, v.viewport.height, v.viewport.zoom],
				[st.zoom, st.text, st.stored, st.viewport.width, st.viewport.height, st.viewport.zoom], "%s: %s" % [s.name, JSON.stringify(op)])
	var flags := [{"started": false}, {"started": true}, {"started": true, "paused": true}, {"started": true, "death": true}, {"started": true, "build_type": "lamp"}]
	for i in flags.size():
		var p := opt_page(flags[i])
		var prevented := p.wheel(-100)
		var g: Dictionary = golden2.wheel_gate[i]
		check(prevented == g.prevented and p.zoom == g.zoom, "the wheel with %s: zoom %s" % [JSON.stringify(flags[i]), g.zoom])
	return true


func test_key_cases_match_browser() -> bool:
	var wrong := 0
	for c in golden2.key_cases:
		var p := opt_page(STATES2[c.state])
		var prevented := p.key(c.code, c.mod == "repeat", c.mod == "ctrlKey")
		var got := [calls_of(p, ["store", "scroll"]), p.zoom, p.paused, menu_or_null(p), p.started, p.build_type, prevented, p.keys.has(c.code)]
		# The Node run's start() is a stand-in that sets started; 0.6's own start()
		# (game.js:125) returns until the art has loaded, so Enter before then only calls it.
		var want_started: bool = c.started and c.state != "not_ready"
		var want := [c.calls, c.zoom, c.paused, c.menu, want_started, c.build, c.prevented, c.key_held]
		var d := diff(got, want)
		if d != "":
			wrong += 1
			check(false, "%s %s %s: %s" % [c.state, c.code, c.mod, d])
	check(wrong == 0, "351 key cases as in 0.6 (%d differ)" % wrong)
	var before_art := opt_page({"assets_ready": false})
	before_art.key("Enter")
	check(not before_art.started and before_art.focus == "BODY", "Enter before the art has loaded calls start(), which returns")
	var p := opt_page({})
	p.focus = "et"
	p.key("Enter")
	check(not p.started and calls_of(p, []).is_empty() and golden2.enter_on_a_title_button.calls.is_empty(),
		"Enter on the title while a button has the focus does not start")
	return true


func test_pad_cases_match_browser() -> bool:
	var wrong := 0
	for c in golden2.pad_cases:
		var p := opt_page(STATES2[c.state])
		p.pad_read_at = 980.0
		var ret := p.pad_frame(c.down, c.axes, 1000.0)
		var got := [calls_of(p, ["store"]), p.zoom, p.paused, menu_or_null(p), p.started, p.build_type, p.input_mode, ret]
		var want := [c.calls, c.zoom, c.paused, c.menu, c.started, c.build, c.input_mode, c.ret]
		var d := diff(got, want)
		if d != "":
			wrong += 1
			check(false, "%s %s %s: %s" % [c.state, JSON.stringify(c.down), JSON.stringify(c.axes), d])
	check(wrong == 0, "189 pad cases as in 0.6 (%d differ)" % wrong)
	check(golden2.pad_dt_cases.size() == 8, "8 frame gaps recorded")
	for c in golden2.pad_dt_cases:
		var p := opt_page({})
		p.pad_read_at = 200000.0 - c.gap
		p.pad_frame([Options.PAD_R3], [0, 0, 0, -1], 200000.0)
		check(p.zoom == c.zoom and p.pad_read_at == c.pad_read_at, "R3 full up on the title after a %s ms frame: zoom %s" % [c.gap, c.zoom])
	return true


func test_dpad_repeat_matches_browser() -> bool:
	var p := opt_page({"started": true, "paused": true, "menu_kind": "pause"})
	p.menu_buttons = ["a", "b"]
	p.menu_rects = {"pause": [[0, 0, 200, 100], [0, 120, 200, 100]]}
	p.pad_read_at = 980.0
	var got := []
	var want := []
	for f in golden2.dpad_repeat.frames:
		p.events.clear()
		p.pad_frame([Options.PAD_DOWN], [0, 0, 0, 0], f.t)
		var moves := 0
		for e in p.events:
			if e[0] == "moveMenu":
				moves += 1
		got.append(moves)
		want.append(int(f.moves))
	same(got, want, "a held d-pad moves at once, again after 260 ms, then every 85 ms, on 16 ms frames")
	return true


func test_pad_zoom_logs_match_browser() -> bool:
	var flags := [{}, {}, {"started": true}, {"started": true}, {"started": true}, {"started": true, "paused": true, "menu_kind": "pause"}]
	var li := 0
	for run in route2.runs:
		for input in run.inputs:
			if input[0] != "pad_log":
				continue
			var log: Array = input[1]
			var p := opt_page(flags[li])
			p.pad_read_at = log[0][0]
			p.zoom = log[1][1]
			var got := []
			var want := []
			for k in range(1, log.size() - 1):
				p.pad_frame([Options.PAD_R3] if log[k][2] else [], [0, 0, 0, log[k][3]], log[k][0])
				got.append(p.zoom)
				want.append(log[k + 1][1])
			same(got, want, "%s, pad log %d: the zoom after each of the browser's %d pad reads, to the bit" % [run.id, li + 1, log.size() - 2])
			li += 1
	check(li == 6, "6 pad logs replayed")
	return true


func test_menu_moves_match_browser() -> bool:
	var n := 0
	for name in golden2.moves:
		var m: Dictionary = golden2.moves[name]
		for i in m.ids.size():
			for d in [["up", 0, -1], ["down", 0, 1], ["left", -1, 0], ["right", 1, 0]]:
				var to: String = m.ids[Options.move_menu(m.rects, i, d[1], d[2])]
				check(to == m.table[m.ids[i] + " " + d[0]], "%s: %s %s goes to %s" % [name, m.ids[i], d[0], m.table[m.ids[i] + " " + d[0]]])
				n += 1
	check(n == 52, "52 moves on the browser's button positions (%d)" % n)
	var probes := 0
	var wrong := 0
	for probe in golden2.move_probes:
		for mv in probe.moves:
			probes += 1
			if Options.move_menu(probe.rects, int(mv[0]), int(mv[1]), int(mv[2])) != int(mv[3]):
				wrong += 1
	check(probes == 236 and wrong == 0, "%d moves on 6 made-up layouts as 0.6's moveMenu makes them (%d differ)" % [probes, wrong])
	return true


func test_menu_actions_match_browser() -> bool:
	for lang in ["et", "en"]:
		for kind in ["pause", "language"]:
			var m: Dictionary = golden2.menus[lang][kind]
			var p := Options.new({}, 1280.0, 720.0)
			p.lang = lang
			p.started = true
			for b in m.buttons:
				p.paused = true
				p.menu_kind = kind
				p.menu_buttons = (Options.PAUSE_BUTTONS if kind == "pause" else Options.LANGUAGE_BUTTONS).duplicate()
				p.events.clear()
				p.press_button(b[0])
				var got := calls_of(p, [])
				got.append(["after", p.paused, menu_or_null(p), p.zoom])
				same(got, m.actions[b[0]], "%s %s: %s pressed" % [lang, kind, b[0]])
	return true


func test_change_language_matches_browser() -> bool:
	for c in golden2.change_language:
		var p := Options.new({}, 1280.0, 720.0)
		p.started = true
		p.save_found = c.saveFound
		p.assets_ready = c.assetsReady
		p.audio_pressed = c.audioPressed == "true"
		if c.menuKind != null:
			p.menu_kind = c.menuKind
		p.events.clear()
		p.change_language(c.value)
		var v := p.view()
		var what := "changeLanguage(%s) from %s" % [c.value, JSON.stringify(c.menuKind)]
		same([p.lang, calls_of(p, []), v.hud.audioButton], [c.language, c.calls, c.audio_text], what)
		if c.saveFound:
			same([v.start_text, v.intro], [c.start_text, c.intro], what + ": the title's continue text")
		if c.assetsReady:
			check(v.load_status == c.load_status, what + ": the load line")
	return true


func test_sound_and_fullscreen_match_browser() -> bool:
	for c in golden2.audio_cases:
		var p := Options.new({}, 1280.0, 720.0)
		p.lang = c.lang
		p.set_volume(30)
		p.events.clear()
		if c.name == "turns off":
			p.audio_on = true
			p.audio_pressed = true
		p.click_audio(c.name == "throws")
		var v := p.view()
		same(calls_of(p, []), c.calls, "sound button, %s, %s" % [c.name, c.lang])
		check(v.aria.audio_pressed == c.pressed, "sound button, %s, %s: aria-pressed %s" % [c.name, c.lang, c.pressed])
		if c.name != "throws":
			check(v.hud.audioButton == c.text, "sound button, %s, %s: %s" % [c.name, c.lang, c.text])
	for c in golden2.volume_cases:
		var p := Options.new({}, 1280.0, 720.0)
		p.set_volume(int(c.value))
		same(calls_of(p, []), c.calls, "volume slider at " + c.value)
	for c in golden2.fullscreen_cases:
		var p := Options.new({}, 1280.0, 720.0)
		p.lang = c.lang
		p.fullscreen = c.name.begins_with("leave")
		p.fullscreen_fails = c.name.ends_with("fails")
		p.click_fullscreen()
		same(calls_of(p, []), c.calls, "fullscreen button, " + c.name)
	return true


func test_options_route_replay() -> bool:
	for r in 3:
		var run: Dictionary = route2.runs[r]
		var p := Options.new(run.stored, 1280.0, 720.0)
		p.menu_rects = {}
		for name in golden2.moves:
			p.menu_rects[name] = golden2.moves[name].rects
		for st in run.steps:
			if st.modal != null and not p.scroll_max.has(st.menu):
				p.scroll_max[st.menu] = st.modal.scroll_max
		var clock := 100000.0
		var k := 0
		for input in run.inputs:
			match input[0]:
				"pad":
					clock += 500.0
					p.pad_frame(input[1], input[2], clock)
				"pad_log":
					var log: Array = input[1]
					check(p.zoom == log[1][1], "%s: the zoom when R3 is first read is the browser's" % run.id)
					p.pad_read_at = log[0][0]
					for j in range(1, log.size() - 1):
						p.pad_frame([Options.PAD_R3] if log[j][2] else [], [0, 0, 0, log[j][3]], log[j][0])
				"key":
					p.key(input[1])
				"click":
					p.click(input[1])
				"wheel":
					p.wheel(input[1])
				"volume":
					p.set_volume(int(input[1]))
				"reload":
					p.reload()
				"record":
					check(k < run.steps.size() and run.steps[k].label == input[1], "%s: step %d is %s" % [run.id, k, input[1]])
					if k < run.steps.size():
						compare_options_step(p, run.steps[k], "%s, %s" % [run.id, input[1]])
					k += 1
		check(k == run.steps.size(), "%s: all %d steps replayed" % [run.id, run.steps.size()])
	return true


func compare_options_step(p: Options, st: Dictionary, what: String) -> void:
	var v := p.view()
	for key in ["started", "paused", "menu", "death", "build", "language", "html_lang", "zoom", "canvas_zoom", "stored_language",
			"stored_zoom", "volume", "fullscreen", "start_text", "load_status", "intro", "hud", "aria", "title_lang"]:
		same(v[key], st[key], what + ": " + key)
	same([v.viewport.width, v.viewport.height, v.viewport.zoom], [st.viewport.width, st.viewport.height, st.viewport.zoom], what + ": the view")
	check(v.stored_save == (st.stored_save != null), what + ": a save is stored" if st.stored_save != null else what + ": no save stored")
	var modelled: bool = st.menu == null or st.menu in Options.MODELLED_MENUS
	if modelled:
		check(p.focus == st.focus, "%s: focus on %s (module %s)" % [what, st.focus, p.focus])
	if st.menu != null:
		check(v.modal.hint == st.modal.hint and v.modal.tabs_hidden == st.modal.tabs_hidden, what + ": the menu's hint and tab row")
	if st.menu != null and modelled:
		same([v.pad_focused, p.menu_buttons], [st.pad_focused, st.menu_ids], what + ": the pad focus")
		# A menu with no buttons keeps 0.6's old index, which nothing reads.
		if not p.menu_buttons.is_empty():
			check(p.menu_index == st.menu_index, what + ": the focused button's index")
		same([v.modal.eyebrow, v.modal.title, v.modal.buttons], [st.modal.eyebrow, st.modal.title, st.modal.buttons], what + ": heading and buttons")
		if st.menu != "newgame":
			same(v.modal.notes, st.modal.notes, what + ": notes")
		if st.menu == "help":
			check(v.modal.scroll == st.modal.scroll, "%s: scrolled to %s (module %s)" % [what, st.modal.scroll, v.modal.scroll])


# ---------- Third slice: the HUD and its toasts ----------

func test_hud_golden_present() -> bool:
	check(str(golden3.get("node", "")).begins_with("v22."), "the HUD golden file names Node 22 (%s)" % golden3.get("node"))
	check(golden3.get("hud_cases", []).size() == 116, "116 HUD cases recorded (58 states in 2 languages)")
	check(golden3.get("refresh_cases", []).size() == 20, "20 refresh cases recorded")
	check(golden3.get("cycle_cases", []).size() == 72, "72 tool cycling cases recorded")
	check(golden3.get("select_cases", []).size() == 10, "10 tool selecting cases recorded")
	check(golden3.get("toast_cases", []).size() == 16, "16 toast scripts recorded (8 in 2 languages)")
	check(golden3.get("controller_cases", []).size() == 2 and golden3.get("tracker_cases", []).size() == 1, "the controller line in 2 languages and one tracker sequence")
	return true


func test_hud_sources_unchanged() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html"]:
		check(FileAccess.get_sha256(root.path_join(f)) == golden3.sources.get(f), f + " is the 0.6 file the HUD golden file read")
	var lines := FileAccess.get_file_as_string(root.path_join("src/game.js")).split("\n").size()
	check(golden3.copied.size() == 10, "10 pieces of game.js copied into the Node run (%d)" % golden3.copied.size())
	for name in golden3.copied:
		var span: Array = golden3.copied[name]
		check(int(span[0]) >= 1 and int(span[1]) >= int(span[0]) and int(span[1]) <= lines, "copied piece %s names lines of game.js" % name)
	same(golden3.copied.updateHUD, [478, 490], "updateHUD is game.js:478-490")
	same(golden3.copied.countdown, [492, 492], "the countdowns are on game.js:492")
	return true


func test_hud_texts_match_browser() -> bool:
	var keys := ["night", "day", "speed", "peace", "erupting", "heat", "water", "protected", "health", "continues", "journal", "keyboard", "pad", "craft_first"]
	var pieces_at := [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
	for lang in ["et", "en"]:
		var g: Dictionary = golden3.texts[lang]
		for i in keys.size():
			var pr: Array = g.pieces[pieces_at[i]]
			check(pr[1] == Hud.TEXT[lang][keys[i]], "%s %s: %s" % [lang, keys[i], pr[1]])
			check(pr[0] == Hud.TEXT["et"][keys[i]], "et %s is the text 0.6 translates" % keys[i])
		check(g.warning == Hud.TEXT[lang].warning, lang + ": the volcano warning")
		var names := []
		var ids := []
		for t in g.tools:
			ids.append(t[0])
			names.append(t[1])
		same(ids, Hud.TOOLS, lang + ": the six tools in 0.6's order")
		same(names, Hud.TEXT[lang].tools, lang + ": the tool names")
		var pts := []
		for n in [0, 1, 2, 5, 11]:
			pts.append("%d%s" % [n, Hud.TEXT[lang].points])
		same(pts, g.points, lang + ": the points line, with the plural after 1")
		var lv := []
		for n in [1, 2, 12]:
			lv.append("%s%d%s" % [Hud.TEXT[lang].level, n, Hud.TEXT[lang].level_keys])
		same(lv, g.level, lang + ": the level line")
		same([Hud.protection_line(0.2, lang), Hud.protection_line(3.0, lang)], g.protection, lang + ": the protection line")
	check(Hud.PAGE_CONTROLLER == golden3.texts.et.pieces[11][0], "index.html starts the controller line as KLAVIATUUR + HIIR")
	return true


func test_max_health_matches_browser() -> bool:
	var n := 0
	for c in golden3.hud_cases:
		var s: Dictionary = c.state
		check(Hud.max_health(int(s.combat), s.charm, s.guardian) == int(s.max_health), "%s: %d hearts at most" % [c.id, s.max_health])
		n += 1
	check(n == 116, "every HUD case checked")
	return true


func test_hud_cases_match_browser() -> bool:
	for c in golden3.hud_cases:
		var want: Dictionary = c.hud.duplicate()
		# Not this slice's: the build panel (GAME-005C) and the tracker's text (GAME-006).
		for k in ["build_hidden", "tracker", "tracker_writes"]:
			want.erase(k)
		same(Hud.hud(c.state, c.lang), want, "%s %s: the HUD" % [c.lang, c.id])
	return true


func hud_case(id: String, lang: String) -> Dictionary:
	for c in golden3.hud_cases:
		if c.id == id and c.lang == lang:
			return c
	return {}


func test_hud_findings() -> bool:
	# Fractional health: a heart is full while its index is below the health.
	var c := hud_case("hearts_2_5_of_5", "et")
	check(c.hud.hearts == "\u2665 \u2665 \u2665 \u2661 \u2661" and c.hud.hearts_label == "2.5 / 5 \u00b7 Elupunktid", "2.5 health shows three full hearts and the label 2.5 / 5")
	# The food bar's width is the raw number; the text rounds up.
	c = hud_case("hunger_33.333333333333336", "et")
	check(c.hud.food_width == "33.333333333333336%" and c.hud.food_text == "34%", "a third of the food: the width keeps 17 digits, the text says 34%")
	# The clock rounds up and changes at 300 s.
	check(hud_case("time_299.5_day_5", "et").hud.time == "P\u00e4ev \u00b7 0:01", "half a second before night the clock says 0:01")
	check(hud_case("time_300_day_7", "en").hud.time == "Night \u00b7 1:00" and hud_case("time_300_day_7", "en").hud.sun == Hud.MOON, "at 300 s it is night with a minute to go")
	check(hud_case("time_359.999_day_12", "et").hud.time == "\u00d6\u00f6 \u00b7 0:01", "a millisecond before the day ends the clock says 0:01")
	# The damage overlay goes past full above 0.55.
	check(hud_case("protect_0_flash_0.6", "et").hud.overlay == "1.0909090909090908", "a flash of 0.6 sets an opacity above 1")
	check(hud_case("protect_2.7_flash_0.3", "et").hud.overlay == "0.5454545454545454", "a flash of 0.3 sets 0.5454545454545454")
	# The volcano warning and the desert line only outdoors in their biome.
	check(hud_case("volcano_age_215", "en").hud.effects == Hud.TEXT.en.warning and hud_case("volcano_age_225", "en").hud.effects == "VOLCANO ERUPTING!", "the volcano warns at 215 s and erupts at 225 s of its 240 s cycle")
	check(hud_case("volcano_age_455", "et").hud.effects != "" and hud_case("volcano_age_465", "et").hud.effects != "" and hud_case("volcano_age_240", "et").hud.effects == "", "the cycle repeats: 455 s warns, 465 s erupts, 240 s is quiet")
	check(hud_case("cave", "et").hud.effects == "\u27a4 KIIRUS 3 s", "in a cave only the potion lines show")
	check(hud_case("volcano_ground_in_cave", "et").hud.effects == "" and hud_case("desert_ground_interior", "en").hud.effects == "", "indoors on volcano or desert ground neither line shows")
	# The prompt line hides in a menu and while Simm is down.
	check(hud_case("paused", "et").hud.interaction_hidden and hud_case("down", "et").hud.interaction_hidden and not hud_case("fresh", "et").hud.interaction_hidden, "the prompt hides in a menu and when Simm is down")
	return true


func test_refresh_cases_match_browser() -> bool:
	for c in golden3.refresh_cases:
		var r := Hud.refresh(c.tools, int(c.tool), c.inventory, int(c.bag_slots), int(c.points), int(c.level), c.journal_title, c.lang)
		var bar := []
		for b in r.hotbar:
			bar.append({"cls": b.cls, "title": b.title, "label": b.label, "pressed": b.pressed, "html": "<kbd>%d</kbd><i>%s</i>" % [b.key, b.tool]})
		r.hotbar = bar
		same(r, c.out, "%s %s: the hotbar, bag, points, level and journal line" % [c.lang, c.id])
	for c in golden3.refresh_cases:
		if c.id == "locked_bow_selected":
			check(c.out.hotbar[3].cls == "tool-slot active locked", c.lang + ": a selected tool not owned shows active and locked")
		if c.id == "points_1_level_2":
			check(c.out.points == ("1 OSKUSPUNKTI" if c.lang == "et" else "1 SKILL POINTS"), c.lang + ": one point takes the plural")
		if c.id == "journal_done":
			check(c.journal_title == null, c.lang + ": with every step done the line falls back to the continuing text")
	return true


func test_tool_cycle_matches_browser() -> bool:
	for c in golden3.cycle_cases:
		var t := Hud.cycle_tool(c.tools, int(c.start), int(c.d))
		check(t == int(c.tool) and t == int(c.active), "%s from %d by %d: tool %d" % [c.tools, c.start, c.d, c.tool])
	return true


func test_tool_select_matches_browser() -> bool:
	for c in golden3.select_cases:
		var r := Hud.select_tool(["hand", "axe"], 0, int(c.i))
		check(r.tool == int(c.tool), "%s slot %d: tool %d" % [c.lang, c.i, c.tool])
		var h := Hud.Hud.new()
		if r.refused:
			h.notify(Hud.TEXT[c.lang].craft_first)
		check((h.toast_text if not h.toast_hidden else null) == c.toast and h.toast_time == float(c.toast_time), "%s slot %d: the toast" % [c.lang, c.i])
		check(r.refused != c.refreshed, "%s slot %d: the hotbar is redrawn only when the tool changes" % [c.lang, c.i])
	return true


func translated(text: String, lang: String) -> String:
	for pr in golden3.texts[lang].pieces:
		if pr[0] == text:
			return pr[1]
	return text


func test_toast_countdowns_match_browser() -> bool:
	var steps := 0
	for c in golden3.toast_cases:
		var h := Hud.Hud.new()
		h.damage_flash = Hud.FLASH_FULL
		h.invulnerable = 3.0
		var k := 0
		var shown := 0
		var bad := 0
		for s in c.script:
			if s[0] == "notify":
				h.notify(translated(s[1], c.lang))
				check(h.toast_text == c.shown[shown], "%s %s: the toast says %s" % [c.lang, c.id, c.shown[shown]])
				shown += 1
				if not same_step(h, c.steps[k]):
					bad += 1
				k += 1
			else:
				for i in int(s[2]):
					h.frame(s[1])
					if not same_step(h, c.steps[k]):
						bad += 1
					k += 1
		check(bad == 0 and k == c.steps.size(), "%s %s: all %d steps the same doubles as 0.6 (%d differ)" % [c.lang, c.id, c.steps.size(), bad])
		steps += k
	check(steps > 2000, "%d countdown steps compared" % steps)
	return true


static func same_step(h, st: Array) -> bool:
	return h.toast_hidden == st[0] and h.toast_time == float(st[1]) and h.damage_flash == float(st[2]) and h.invulnerable == float(st[3])


static func first_hidden(st: Array) -> int:
	for i in st.size():
		if st[i][0]:
			return i
	return -1


func toast_case(id: String) -> Dictionary:
	for c in golden3.toast_cases:
		if c.id == id and c.lang == "et":
			return c
	return {}


func test_toast_findings() -> bool:
	# Step 0 is the notify; step n is after the nth frame.
	check(first_hidden(toast_case("frames_60hz").steps) == 241, "at 60 frames a second the toast hides after the 241st frame, not the 240th")
	check(toast_case("frames_60hz").steps[240][1] > 0.0, "after 240 frames of 1/60 s the toast still has %s s left" % toast_case("frames_60hz").steps[240][1])
	check(first_hidden(toast_case("frames_capped").steps) == 81, "at the 0.05 s frame cap it hides after the 81st frame")
	check(first_hidden(toast_case("frames_144hz").steps) == 576, "at 144 frames a second it hides after the 576th frame")
	check(first_hidden(toast_case("zero_frames").steps) == 6, "frames of 0 s do not count it down; one frame of 4 s hides it")
	var rep := toast_case("replaced")
	check(rep.shown.size() == 2 and rep.steps[41][1] == 4.0 and first_hidden(rep.steps) == 41 + 81, "a new toast replaces the old one and gets the full 4 s again")
	check(not toast_case("late_notify").steps[200][0] and toast_case("late_notify").steps[199][1] < -9.0, "toastTime keeps falling with no toast shown; the next notify sets it back to 4")
	# In a menu update does not run (game.js:882), so none of the three counts down.
	var h := Hud.Hud.new()
	h.notify("x")
	h.damage_flash = 0.3
	h.invulnerable = 2.0
	check(h.toast_time == 4.0 and h.damage_flash == 0.3 and h.invulnerable == 2.0, "with no update frame the toast, the flash and the protection hold")
	return true


func test_controller_line_matches_browser() -> bool:
	for c in golden3.controller_cases:
		var h := Hud.Hud.new()
		for st in c.steps:
			h.controller(st[0], c.lang)
			check(h.controller_text == st[1] and h.controller_writes == int(st[2]), "%s pad %s: %s, written %d times" % [c.lang, st[0], st[1], st[2]])
	check(int(golden3.controller_cases[0].steps[0][2]) == 0 and int(golden3.controller_cases[1].steps[0][2]) == 1,
		"in Estonian the first write waits for a pad; in English the first frame writes")
	return true


func test_tracker_writes_match_browser() -> bool:
	var h := Hud.Hud.new()
	for st in golden3.tracker_cases[0].steps:
		h.track(st[0], st[1])
		check(h.tracker_text == st[2] and h.tracker_writes == int(st[3]), "%s: written %d times" % [st[2], st[3]])
	h.track("LEINA", "Porgand: 1/3")
	check(h.tracker_writes == 4, "the same text again is not written")
	h.language_changed()
	h.track("LEINA", "Porgand: 1/3")
	check(h.tracker_writes == 5, "after a language change the same text is written once more")
	return true


# ---------- Third slice: the route in browser 0.6 ----------

## Chromium keeps a style number to 6 significant digits: 0.6 writes
## "33.38349850000002%" and the page reads back "33.3835%". At a value within
## a hair of halfway (33.30325000000015, 33.288251500000165) Chromium's last
## digit goes either way, so this checks the 6 digits and the distance: at most
## half a unit of the 6th digit from what 0.6 wrote.
static func css_kept(written: String, kept: String) -> bool:
	if written.ends_with("%") != kept.ends_with("%"):
		return false
	var x := Options.js_number(written.trim_suffix("%"))
	var y := Options.js_number(kept.trim_suffix("%"))
	if x == 0.0:
		return kept.trim_suffix("%") == "0"
	var digits := kept.trim_suffix("%").replace("-", "").replace(".", "").lstrip("0")
	var unit := pow(10.0, floor(log(absf(x)) / log(10.0)) - 5.0)
	return digits.length() <= 6 and absf(x - y) <= unit * 0.5000001


func test_hud_route_present() -> bool:
	check(str(route3.get("chromium", "")).begins_with("158."), "the HUD route names Chromium 158 (%s)" % route3.get("chromium"))
	check(route3.get("runs", []).size() == 3, "3 browser runs recorded")
	var steps := 0
	for r in route3.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
	check(steps == 58, "58 recorded steps (%d)" % steps)
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	for f in ["src/game.js", "src/model.js", "src/i18n.js", "src/index.html", "gameplay/GAME-007/fixtures/browser_saves.json"]:
		check(FileAccess.get_sha256(root.path_join(f)) == route3.sources.get(f), f + " is the file the browser runs read")
	return true


func test_hud_route_replay() -> bool:
	for run in route3.runs:
		var h := Hud.Hud.new()
		var pad_in: bool = run.pad_at_load
		var drawn_in_menu := false
		var k := 0
		var lang := ""
		var toast_writes := 0
		var last_elapsed := 0.0
		var prev = null
		for input in run.inputs:
			match input[0]:
				"pad_in":
					pad_in = input[1]
				"click":
					if String(input[1]).contains("data-language"):
						drawn_in_menu = true
				"record":
					var st: Dictionary = run.steps[k]
					var what := "%s, %s" % [run.id, st.label]
					check(st.label == input[1], "%s: step %d is %s" % [run.id, k, input[1]])
					if not st.paused:
						drawn_in_menu = false
					# The HUD: computed from the game's values; while a menu is open
					# 0.6 keeps the last frame's HUD unless a language change redrew it.
					var s: Dictionary = st.state.duplicate()
					s.paused = drawn_in_menu
					var v := Hud.hud(s, st.language)
					for key in ["hearts", "hearts_hurt", "hearts_protected", "hearts_label", "food_text", "sun", "day", "time", "effects", "protection", "interaction_hidden"]:
						same(v[key], st.hud[key], what + ": " + key)
					check(css_kept(v.food_width, st.hud.food_width), "%s: the food bar %s kept as %s" % [what, v.food_width, st.hud.food_width])
					check(css_kept(v.overlay, st.hud.overlay), "%s: the overlay %s kept as %s" % [what, v.overlay, st.hud.overlay])
					check(Hud.max_health(int(s.combat), s.charm, s.guardian) == int(s.max_health), what + ": the most hearts")
					# refresh: the hotbar, bag, points, level and journal line.
					var r := Hud.refresh(s.tools, int(s.tool), s.inventory, int(s.bag_slots), int(s.points), int(s.level), s.journal_title, st.language)
					var bar := []
					for b in r.hotbar:
						bar.append({"cls": b.cls, "title": b.title, "label": b.label, "pressed": b.pressed, "key": str(b.key)})
					r.hotbar = bar
					same(r, st.bar, what + ": the hotbar, bag, points, level and journal line")
					# The toast: shown while its time is above 0, with the text written last.
					check(st.toast_hidden == (float(s.toast_time) <= 0.0), what + ": the toast shows exactly while its time is above 0")
					if int(st.write_counts.toast) > 0:
						check(st.toast == run.writes.toast[int(st.write_counts.toast) - 1], what + ": the toast shows the text written last")
					# The module's toast, fed the same notifies and the game time between steps.
					if int(st.write_counts.toast) > toast_writes:
						toast_writes = int(st.write_counts.toast)
						h.notify(run.writes.toast[toast_writes - 1])
						last_elapsed = float(s.toast_time) + float(s.elapsed) - Hud.TOAST_SECONDS
					h.frame(float(s.elapsed) - last_elapsed)
					last_elapsed = float(s.elapsed)
					if toast_writes > 0:
						check(absf(h.toast_time - float(s.toast_time)) < 1e-9 and h.toast_hidden == st.toast_hidden, "%s: the module's toast has %s s left (browser %s)" % [what, h.toast_time, s.toast_time])
					# The controller line and the tracker, written only on change.
					if lang != "" and st.language != lang:
						h.language_changed()
					lang = st.language
					h.controller(pad_in, lang)
					check(h.controller_text == st.controller and h.controller_writes == int(st.write_counts.controllerStatus),
						"%s: controller line %s, written %d times (module %d)" % [what, st.controller, st.write_counts.controllerStatus, h.controller_writes])
					var parts: PackedStringArray = String(st.tracker).split(" \u00b7 ", true, 1)
					h.track(parts[0], parts[1])
					check(h.tracker_text == st.tracker and h.tracker_writes == int(st.write_counts.questTracker), "%s: tracker written %d times" % [what, st.write_counts.questTracker])
					# Tool cycling by LB and RB.
					if st.label in ["RB", "LB"]:
						check(Hud.cycle_tool(s.tools, int(prev.state.tool), 1 if st.label == "RB" else -1) == int(s.tool), "%s: tool %d" % [what, s.tool])
					prev = st
					k += 1
		check(k == run.steps.size(), "%s: all %d steps replayed" % [run.id, run.steps.size()])
	return true


func route_step(run_id: String, label: String) -> Dictionary:
	for r in route3.runs:
		if r.id == run_id:
			for st in r.steps:
				if st.label == label:
					return st
	return {}


func test_hud_route_findings() -> bool:
	# In a menu nothing counts down: the same game time, toast, potions and protection.
	var a := route_step("camp_nightfall_et", "Menu: pause menu")
	var b := route_step("camp_nightfall_et", "pause menu, 1.5 s later")
	same([a.state.elapsed, a.state.toast_time, a.state.speed, a.state.time], [b.state.elapsed, b.state.toast_time, b.state.speed, b.state.time], "1.5 s in the pause menu: the game time, the toast, the potion and the clock all hold")
	check(not b.toast_hidden and b.toast == "Tere tagasi, Simm!", "the welcome toast stays up behind the pause menu")
	# The prompt line stays as the last frame drew it; a language change redraws the HUD.
	check(not b.hud.interaction_hidden, "behind the pause menu the prompt line is still shown")
	var c := route_step("camp_nightfall_et", "English chosen in the list")
	check(c.hud.interaction_hidden and c.hud.time.begins_with("Night"), "after English is chosen in the open list the HUD is redrawn in English with the prompt hidden")
	check(not route_step("camp_nightfall_et", "B: list closed").hud.interaction_hidden, "the next game frame shows the prompt again")
	# The night toast.
	check(route_step("camp_nightfall_et", "1 s later").toast == "\u00d6\u00f6 saabus. L\u00f5ke, t\u00f5rvik ja kodu kaitsevad sind." and route_step("camp_nightfall_et", "1 s later").hud.time == "\u00d6\u00f6 \u00b7 1:00", "at nightfall the clock says 1:00 and the night toast replaces the welcome")
	# Chromium keeps 6 digits of the width 0.6 writes.
	var shorter := 0
	var all := 0
	for r in route3.runs:
		for st in r.steps:
			all += 1
			var written := Options.js_number_text(st.state.hunger) + "%"
			if written != st.hud.food_width and css_kept(written, st.hud.food_width):
				shorter += 1
	check(shorter >= 50, "in %d of %d steps Chromium keeps fewer digits of the food bar width than 0.6 writes" % [shorter, all])
	# The controller line: one write per change, none at load in Estonian without a pad.
	var run: Dictionary = route3.runs[0]
	same(run.writes.controllerStatus, ["XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST", "KLAVIATUUR + HIIR", "XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST", "XBOX \u00b7 VIEW BAG \u00b7 Y BUILD \u00b7 RT TOOL"],
		"the controller line is written 4 times in 25 steps: pad in, out, in, then English")
	check(int(route_step("camp_nightfall_et", "title, no pad").write_counts.controllerStatus) == 0, "in Estonian with no pad nothing is written at load")
	for r in route3.runs:
		for key in ["controllerStatus", "questTracker"]:
			var list: Array = r.writes[key]
			for i in range(1, list.size()):
				check(list[i] != list[i - 1], "%s %s: each write changes the text" % [r.id, key])
	# The desert heat: hurt and protected, the overlay and the protection line.
	var d := route_step("desert_heat_en", "A: the save continues")
	check(d.hud.hearts_hurt and d.hud.hearts_protected and d.hud.protection == "\u25c8 Temporary protection \u00b7 2 s" and d.toast == "HOT! DRINK WATER OR FIND THE OASIS.", "the desert heat hurts: both marks, the protection line and the heat toast")
	check(route_step("desert_heat_en", "400 ms later").hud.overlay == "0" and route_step("desert_heat_en", "400 ms later").hud.hearts_protected, "the flash is over after 0.55 s while the protection runs on")
	# The volcano: quiet, the warning, the eruption.
	check(route_step("volcano_et", "2 s later").hud.effects == "" and route_step("volcano_et", "3 s later").hud.effects == Hud.TEXT.et.warning and route_step("volcano_et", "12 s later").hud.effects == "VULKAAN PURSKAB!", "on the volcano: quiet, then the warning, then the eruption")
	return true


# ---------- Fourth slice: the pointer, key up, blur, Alt and Meta, the camera turn, the chest and the whale game ----------

const STATES4 := {
	"chest": {"started": true, "paused": true, "menu_kind": "chest"},
	"whale_ready": {"started": true, "paused": true, "menu_kind": "whale", "whale_playing": false},
	"whale_playing": {"started": true, "paused": true, "menu_kind": "whale", "whale_playing": true},
}
const ROOM_RECT := {"left": 0, "top": 0, "width": 1280, "height": 720}


static func state4(name: String) -> Dictionary:
	return STATES2[name] if STATES2.has(name) else STATES4[name]


## A height lookup that answers from the heights the Node run recorded, in the
## order 0.6 asked for them, and counts each point that is not the recorded one.
## Returns [counters, Callable].
static func recorded_heights(heights: Array) -> Array:
	var st := {"i": 0, "bad": 0, "extra": 0}
	var f := func(x: float, y: float) -> float:
		if st.i >= heights.size():
			st.extra += 1
			return 0.0
		var e: Array = heights[st.i]
		st.i += 1
		if float(e[0]) != x or float(e[1]) != y:
			st.bad += 1
		return float(e[2])
	return [st, f]


func test_input_golden_present() -> bool:
	var counts := {"modifier_cases": 792, "menu_key_cases": 198, "menu_pad_cases": 78, "whale_rt_reads": 5,
		"keyup_cases": 12, "focus_cases": 12, "camera_cases": 60, "pointer_world_cases": 480,
		"pointer_move_cases": 98, "pointer_button_cases": 6, "menu_pointer_cases": 5, "rotate_cases": 48}
	for k in counts:
		var n: int = golden4.get(k, []).size()
		check(n == counts[k], "%d %s recorded (%d)" % [counts[k], k, n])
	check(golden4.get("states", {}).size() == 12 and golden4.get("codes", []).size() == 33, "12 states and 33 key codes")
	check(str(golden4.get("node", "")).begins_with("v22."), "the golden file names Node 22 (%s)" % golden4.get("node"))
	return true


func test_input_sources_unchanged() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html"]:
		check(FileAccess.get_sha256(root.path_join(f)) == golden4.sources.get(f), f + " is the 0.6 file the golden file read")
	check(golden4.sources.get("src/game.js") == golden2.sources.get("src/game.js"), "the same game.js as the second slice's golden file")
	var lines := FileAccess.get_file_as_string(root.path_join("src/game.js")).split("\n")
	check(golden4.copied.size() == 34, "34 pieces of game.js copied into the Node run (%d)" % golden4.copied.size())
	for name in golden4.copied:
		var span: Array = golden4.copied[name]
		check(int(span[0]) >= 1 and int(span[1]) >= int(span[0]) and int(span[1]) <= lines.size(), "copied piece %s names lines of game.js" % name)
	var heads := {"isOutside": "function isOutside(", "rotateCamera": "function rotateCamera(", "keyup": "window.addEventListener('keyup'",
		"blur": "window.addEventListener('blur'", "pointerWorld": "function pointerWorld(", "pointermove": "canvas.addEventListener('pointermove'",
		"pointerdown": "canvas.addEventListener('pointerdown'"}
	for name in heads:
		var line: String = lines[int(golden4.copied[name][0]) - 1]
		check(line.strip_edges().begins_with(heads[name]), "game.js:%d is %s" % [golden4.copied[name][0], name])
	check(lines[161].contains("pointermove") and lines[161].contains("focusMenu"), "game.js:162 is the menu buttons' pointermove")
	return true


func test_modifier_cases_match_browser() -> bool:
	var wrong := 0
	var acting := 0
	for c in golden4.modifier_cases:
		if not c.calls.is_empty() or c.prevented or c.key_held:
			acting += 1
		var p := opt_page(state4(c.state))
		var prevented := p.key(c.code, false, true)
		var got := [calls_of(p, ["store", "scroll"]), prevented, p.keys.get(c.code, false) == true, p.paused, menu_or_null(p), p.started]
		var want := [c.calls, c.prevented, c.key_held, c.paused, c.menu, c.started]
		var d := diff(got, want)
		if d != "":
			wrong += 1
			check(false, "%s %s %s: %s" % [c.state, c.code, c.mod, d])
	check(acting == 0, "with Alt or Meta held no key acts, is held or is kept from the page, in any of the 12 states (%d of 792 act)" % acting)
	check(wrong == 0, "792 Alt and Meta cases as in 0.6 (%d differ)" % wrong)
	return true


func test_menu_key_cases_match_browser() -> bool:
	var wrong := 0
	for c in golden4.menu_key_cases:
		var p := opt_page(STATES4[c.state])
		var prevented := p.key(c.code, c.mod == "repeat", false)
		var got := [calls_of(p, ["store", "scroll"]), p.zoom, p.paused, menu_or_null(p), p.started, p.build_type, prevented, p.keys.has(c.code), p.whale_held]
		var want := [c.calls, c.zoom, c.paused, c.menu, c.started, c.build, c.prevented, c.key_held, c.whale_held]
		var d := diff(got, want)
		if d != "":
			wrong += 1
			check(false, "%s %s %s: %s" % [c.state, c.code, c.mod, d])
	check(wrong == 0, "198 keys in the chest menu and the whale game as in 0.6 (%d differ)" % wrong)
	return true


func test_menu_pad_cases_match_browser() -> bool:
	var wrong := 0
	for c in golden4.menu_pad_cases:
		var p := opt_page(STATES4[c.state])
		if c.space_held:
			p.keys["Space"] = true
		p.pad_read_at = 980.0
		var ret := p.pad_frame(c.down, c.axes, 1000.0)
		var got := [calls_of(p, ["store"]), p.zoom, p.paused, menu_or_null(p), p.started, p.build_type, p.input_mode, p.whale_held, ret]
		var want := [c.calls, c.zoom, c.paused, c.menu, c.started, c.build, c.input_mode, c.whale_held, c.ret]
		var d := diff(got, want)
		if d != "":
			wrong += 1
			check(false, "%s %s %s space %s: %s" % [c.state, JSON.stringify(c.down), JSON.stringify(c.axes), c.space_held, d])
	check(wrong == 0, "78 pad reads in the chest menu and the whale game as in 0.6 (%d differ)" % wrong)
	var p := opt_page(STATES4.whale_playing)
	p.pad_read_at = 980.0
	for r in golden4.whale_rt_reads:
		p.events.clear()
		p.pad_frame(r.down, [0, 0, 0, 0], 1000.0)
		same([p.whale_held, calls_of(p, ["store"])], [r.whale_held, r.calls], "RT %s on one whale game: held as the button is" % JSON.stringify(r.down))
	return true


func test_keyup_and_focus_match_browser() -> bool:
	for c in golden4.keyup_cases:
		var r := InputRules.key_up({"Space": true, "KeyW": true}, c.code)
		same([r.calls, r.keys, r.get("whale_held", true)], [c.calls, c.keys, c.whale_held], "key up %s in %s" % [c.code, c.state])
		same(c.charge, {"time": 0.3}, "key up %s in %s: the charge is left to endAction" % [c.code, c.state])
	for c in golden4.focus_cases:
		var r: Dictionary
		match c.kind:
			"blur": r = InputRules.blur()
			"hidden": r = InputRules.visibility_change(true)
			"shown": r = InputRules.visibility_change(false)
			"pagehide": r = InputRules.page_hide()
		var after := {"keys": {"Space": true, "KeyD": true}, "charge": {"time": 0.3}, "last": 1234.5, "calls": []}
		after.merge(r, true)
		same([after.calls, after.keys, after.charge, after.last], [c.calls, c.keys, c.charge, c.last], "%s in %s" % [c.kind, c.state])
		check(c.paused == (c.state == "pause"), "%s in %s leaves the pause as it was" % [c.kind, c.state])
	for kind in ["blur", "hidden", "shown", "pagehide"]:
		var rows: Array = golden4.focus_cases.filter(func(x): return x.kind == kind)
		var first: Dictionary = rows[0]
		for x in rows:
			same([x.calls, x.keys, x.charge, x.last], [first.calls, first.keys, first.charge, first.last], "%s does the same in %s as in %s" % [kind, x.state, first.state])
	return true


func test_camera_cases_match_browser() -> bool:
	var names := {}
	for c in golden4.camera_cases:
		var r := InputRules.rotate_camera(c.camera, c.place == "cave", c.place == "interior", int(c.d), c.lang)
		same([r.camera, r.calls, r.pointer_cleared], [c.camera_after, c.calls, c.pointer_cleared],
			"%s %s camera %s turned %s" % [c.lang, c.place, c.camera, c.d])
		if not c.calls.is_empty():
			names[c.calls[1][1]] = true
	check(names.size() == 10, "8 view toasts and 2 for a camera between views (%d)" % names.size())
	return true


func test_rotate_vector_matches_browser() -> bool:
	for c in golden4.rotate_cases:
		same(InputRules.rotate_vector(float(c.x), float(c.y), c.quarter), c.out, "model.js rotateVector(%s, %s, %s)" % [c.x, c.y, c.quarter])
	return true


func test_pointer_world_matches_browser() -> bool:
	var wrong := 0
	var terrain_wrong := 0
	var heights_seen := {}
	var lifted := 0
	for c in golden4.pointer_world_cases:
		var hs := recorded_heights(c.heights)
		var st: Dictionary = hs[0]
		var pos := InputRules.pointer_world(float(c.client[0]), float(c.client[1]), c.rect, float(c.viewport[0]), float(c.viewport[1]),
			float(c.cam[0]), float(c.cam[1]), c.camera, c.outside, hs[1])
		var d := diff(pos, c.pos)
		if d != "" or st.bad != 0 or st.extra != 0 or st.i != c.heights.size():
			wrong += 1
			check(false, "%s camera %s client %s: %s, %d of %d heights asked, %d at other points" % [c.place, c.camera, JSON.stringify(c.client), d, st.i, c.heights.size(), st.bad])
		check(c.heights.size() == (3 if c.outside else 0), "%s: 0.6 asks for %d heights" % [c.place, c.heights.size()])
		# The same answer with GAME-006's copy of model.js:114 in place of the recorded heights.
		var asked := []
		var real := func(x: float, y: float) -> float:
			var h: int = terrain.height_at(x, y)
			asked.append([x, y, h])
			return float(h)
		var pos2 := InputRules.pointer_world(float(c.client[0]), float(c.client[1]), c.rect, float(c.viewport[0]), float(c.viewport[1]),
			float(c.cam[0]), float(c.cam[1]), c.camera, c.outside, real)
		if diff(pos2, c.pos) != "" or diff(asked, c.heights) != "":
			terrain_wrong += 1
		for e in c.heights:
			heights_seen[int(e[2])] = true
		if c.outside and diff(pos, InputRules.rotate_vector(
				(float(c.client[0]) - float(c.rect.left)) * float(c.viewport[0]) / float(c.rect.width) + float(c.cam[0]),
				(float(c.client[1]) - float(c.rect.top)) * float(c.viewport[1]) / float(c.rect.height) + float(c.cam[1]), -c.camera)) != "":
			lifted += 1
	check(wrong == 0, "480 pointer points as in 0.6, each height asked at 0.6's point (%d differ)" % wrong)
	check(terrain_wrong == 0, "the same 480 points with the real terrain's heights (%d differ)" % terrain_wrong)
	check(heights_seen.size() >= 5, "the cases cover %d different heights" % heights_seen.size())
	check(lifted > 100, "%d outdoor points are moved by the height under them" % lifted)
	return true


func test_pointer_move_matches_browser() -> bool:
	var wrong := 0
	for c in golden4.pointer_move_cases:
		var outside: bool = c.get("outside", false)
		var player: Array = c.get("player", [192, 240])
		var hs := recorded_heights(c.get("heights", []))
		var pos := InputRules.pointer_world(float(c.client[0]), float(c.client[1]), ROOM_RECT, float(c.viewport[0]), float(c.viewport[1]),
			float(c.cam[0]), float(c.cam[1]), c.get("camera", 0), outside, hs[1])
		var r := InputRules.pointer_move(float(c.movement[0]), float(c.movement[1]), pos, float(player[0]), float(player[1]), int(c.face_before))
		var got := [r.get("aim", [1, 0]), r.get("face", c.face_before), r.get("pointer", null), r.get("input_mode", "pad")]
		var d := diff(got, [c.aim, c.face, c.pointer, c.input_mode])
		if d != "" or not c.calls.is_empty():
			wrong += 1
			check(false, "client %s move %s face %s: %s" % [JSON.stringify(c.client), JSON.stringify(c.movement), c.face_before, d])
	check(wrong == 0, "98 pointer moves as in 0.6 (%d differ)" % wrong)
	return true


func test_pointer_buttons_match_browser() -> bool:
	var flags := {"title": [false, false, false, false], "playing": [true, false, false, false], "pause": [true, true, false, false],
		"dead": [true, false, true, false], "building": [true, false, false, true], "not_ready": [false, false, false, false]}
	for c in golden4.pointer_button_cases:
		var f: Array = flags[c.state]
		var pos := InputRules.pointer_world(700.0, 300.0, ROOM_RECT, 640.0, 360.0, -128.0, 80.0, 0, false, Callable())
		var down := InputRules.pointer_down(f[0], f[1], f[2], f[3], 7, pos)
		same([down.calls, down.get("input_mode", "pad")], [c.pointerdown.calls, c.pointerdown.input_mode], "pointerdown in " + c.state)
		same(c.pointerdown.charge, {"time": 0.4}, "pointerdown in %s leaves the charge to beginAction" % c.state)
		var up_calls := []
		for x in c.pointerup.calls:
			up_calls.append([x[0]])
			check(x.size() == 2 and int(x[1].pointerId) == 7, "pointerup in %s hands endAction the event" % c.state)
		same(InputRules.pointer_up(), up_calls, "pointerup in " + c.state)
		var cancel := InputRules.pointer_cancel()
		same([cancel.calls, cancel.charge], [c.pointercancel.calls, c.pointercancel.charge], "pointercancel in " + c.state)
	return true


func test_menu_pointer_matches_browser() -> bool:
	for c in golden4.menu_pointer_cases:
		var b := InputRules.menu_pointer_move(int(c.button), int(c.focused_before), float(c.movement[0]), float(c.movement[1]))
		var calls := [] if b < 0 else [["focusMenu", b, false]]
		var focused := int(c.focused_before) if b < 0 else b
		same([calls, focused], [c.calls, c.focused], "pointer over button %s moved %s" % [c.button, JSON.stringify(c.movement)])
	return true


func test_input_texts_match_browser() -> bool:
	for lang in ["et", "en"]:
		var t: Dictionary = golden4.texts[lang]
		var m: Dictionary = InputRules.TEXT[lang]
		same([m.view, m.names, m.tail], [t["Vaade: "], [t["P\u00d5HI"], t["IDA"], t["L\u00d5UNA"], t["L\u00c4\u00c4S"]], t[" \u00b7 Z/V v\u00f5i D-pad \u2190/\u2192"]],
			"the camera turn's texts in " + lang)
	return true


## What 0.6 does that a port could easily do otherwise, each read from the golden file.
func test_input_findings() -> bool:
	var row := func(list: Array, keys: Dictionary):
		for x in list:
			var ok := true
			for k in keys:
				if diff(x.get(k), keys[k]) != "":
					ok = false
			if ok:
				return x
		return {}
	var enter = row.call(golden4.menu_key_cases, {"state": "whale_playing", "code": "Enter", "mod": null})
	var pad_a = row.call(golden4.menu_pad_cases, {"state": "whale_playing", "down": [0], "space_held": false})
	same([enter.calls, pad_a.calls, pad_a.input_mode], [[["activateMenu"]], [], "pad"],
		"during the whale game Enter presses the focused button, while pad A only takes the pad as the input")
	for s in ["chest", "whale_ready"]:
		var rt = row.call(golden4.menu_pad_cases, {"state": s, "down": [7]})
		check(rt.whale_held == true, "RT sets the whale's hold in the %s menu too" % s)
	var on_simm = row.call(golden4.pointer_move_cases, {"client": [640, 320], "movement": [1, 0], "face_before": 1})
	same([on_simm.aim, on_simm.pointer], [[0, 0], [192, 240]], "a pointer on Simm's own point aims 0, 0")
	var space_title = row.call(golden4.keyup_cases, {"state": "title", "code": "Space"})
	same(space_title.calls, [["endAction"]], "Space up calls endAction on the title too")
	var w = row.call(golden4.keyup_cases, {"state": "playing", "code": "KeyQ"})
	check(w.keys.has("KeyQ") and w.keys.KeyQ == false, "key up leaves the key in the table as false, even one never pressed")
	var half = row.call(golden4.camera_cases, {"lang": "en", "place": "outside", "camera": 1.5, "d": 1})
	same([half.camera_after, half.calls[1][1]], [2.5, "View: undefined \u00b7 Z/V or D-pad \u2190/\u2192"],
		"a camera between views steps by 1 and names the view undefined")
	var blur = row.call(golden4.focus_cases, {"state": "pause", "kind": "blur"})
	same([blur.paused, blur.last], [true, 1234.5], "blur neither pauses nor resets the frame clock")
	var x = row.call(golden4.menu_pad_cases, {"state": "chest", "down": [2]})
	same(x.calls, [["transferFocusedStack"]], "pad X in the chest menu moves the focused stack")
	var cave = row.call(golden4.camera_cases, {"lang": "et", "place": "cave", "camera": 0, "d": 1})
	same(cave.calls, [], "the camera turn in a cave is refused without a toast")
	return true


# ---------- Fourth slice: the route played in browser 0.6 ----------

## Each recorded step with the inputs sent since the step before it:
## [{inputs, prev, step}], the first step's prev being {}.
static func route4_pairs(run: Dictionary) -> Array:
	var out := []
	var since := []
	var prev := {}
	var i := 0
	for x in run.inputs:
		if x[0] == "record":
			var st: Dictionary = run.steps[i]
			out.append({"inputs": since, "prev": prev, "step": st})
			prev = st
			since = []
			i += 1
		else:
			since.append(x)
	return out


func route4_run(id: String) -> Dictionary:
	for r in route4.get("runs", []):
		if r.id == id:
			return r
	return {}


func route4_step(id: String, label: String) -> Dictionary:
	for s in route4_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


func test_input_route_present() -> bool:
	check(str(route4.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route4.get("chromium"))
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html"]:
		check(route4.get("sources", {}).get(f) == golden4.sources.get(f), f + ": the browser runs read the file the golden file read")
	check(route4.get("runs", []).size() == 3, "3 browser runs recorded")
	var steps := 0
	var moves := 0
	for r in route4.get("runs", []):
		steps += r.steps.size()
		moves += r.moves.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		var records: int = r.inputs.filter(func(x): return x[0] == "record").size()
		check(records == r.steps.size(), r.id + ": one record input for each step")
	check(steps == 54, "54 recorded steps (%d)" % steps)
	check(moves == 9, "9 pointer moves seen by the canvas (%d)" % moves)
	check(route4_run("camp_mouse_et").dispatches.size() == 5, "5 events dispatched by the script, all in the camp run")
	return true


## The pointer: each move the canvas saw, through pointer_world (with the real
## terrain's heights) and pointer_move, against the aim, the face and the point
## the browser kept.
func test_input_route_pointer() -> bool:
	var replayed := 0
	for r in route4.runs:
		var mi := 0
		for pair in route4_pairs(r):
			var step: Dictionary = pair.step
			var prev: Dictionary = pair.prev
			for x in pair.inputs:
				if x[0] != "mouse_move":
					continue
				var m: Array = r.moves[mi]
				mi += 1
				check(float(m[0]) == float(x[1]) and float(m[1]) == float(x[2]), "%s: the canvas saw the move at %s, %s" % [r.id, x[1], x[2]])
				same([step.cam, step.viewport, step.camera, step.x, step.y], [prev.cam, prev.viewport, prev.camera, prev.x, prev.y],
					"%s %s: the view and Simm did not move during the pointer move" % [r.id, step.label])
				var outside: bool = not step.in_cave and not step.interior
				var pos := InputRules.pointer_world(float(m[0]), float(m[1]), step.rect, float(step.viewport[0]), float(step.viewport[1]),
					float(step.cam[0]), float(step.cam[1]), step.camera, outside, terrain.height_at)
				var got := InputRules.pointer_move(float(m[2]), float(m[3]), pos, float(step.x), float(step.y), int(prev.face))
				same([got.aim, got.face, got.pointer, got.input_mode], [step.aim, step.face, step.pointer, step.input_mode],
					"%s %s: the aim, the face and the point as in 0.6" % [r.id, step.label])
				replayed += 1
		check(mi == r.moves.size(), "%s: every move the canvas saw was replayed" % r.id)
	check(replayed == 9, "9 pointer moves replayed (%d)" % replayed)
	var cave := route4_step("cave_chest_en", "mouse to 640, 360")
	check(cave.camera == 1 and cave.in_cave, "the cave run's pointer was read at camera 1, in the cave, where it is not turned")
	return true


## The camera turn: each Z, V and d-pad left or right, with and without Alt or
## Meta, through rotate_camera (or, with a modifier, options_rules' key), against
## the browser's camera, toast and pointer.
func test_input_route_camera() -> bool:
	var turns := 0
	var refused := 0
	var modified := 0
	for r in route4.runs:
		for pair in route4_pairs(r):
			var step: Dictionary = pair.step
			var prev: Dictionary = pair.prev
			var d := 0
			var mod := false
			for x in pair.inputs:
				if x[0] == "press" and (x[1].ends_with("KeyZ") or x[1].ends_with("KeyV")):
					d = -1 if x[1].ends_with("KeyZ") else 1
					mod = x[1].contains("+")
				elif x[0] == "pad" and diff(x[1], [Options.PAD_LEFT]) == "":
					d = -1
				elif x[0] == "pad" and diff(x[1], [Options.PAD_RIGHT]) == "":
					d = 1
			if d == 0:
				continue
			if mod:
				var p := opt_page({"started": true})
				var code := "KeyZ" if d < 0 else "KeyV"
				p.key(code, false, true)
				same([calls_of(p, []), step.camera, step.toast_count, step.pointer], [[], prev.camera, prev.toast_count, prev.pointer],
					"%s %s: no turn with the modifier" % [r.id, step.label])
				modified += 1
				continue
			var want := InputRules.rotate_camera(prev.camera, step.in_cave, step.interior, d, r.lang)
			check(diff(step.camera, want.camera) == "", "%s %s: camera %s as in 0.6 (%s)" % [r.id, step.label, want.camera, step.camera])
			if want.calls.is_empty():
				refused += 1
				same([step.toast_count, step.pointer], [prev.toast_count, prev.pointer], "%s %s: refused without a toast" % [r.id, step.label])
			else:
				turns += 1
				check(step.toast_count == prev.toast_count + 1 and r.toasts[step.toast_count - 1] == want.calls[1][1],
					"%s %s: the toast %s" % [r.id, step.label, want.calls[1][1]])
				check(step.pointer == null, "%s %s: the pointer is forgotten" % [r.id, step.label])
	check(turns == 5 and refused == 2 and modified == 2, "5 turns, 2 refused in the cave, 2 with Alt or Meta (%d, %d, %d)" % [turns, refused, modified])
	var alt4 := route4_step("camp_mouse_et", "Alt+4")
	check(alt4.tool == 0, "Alt+4 does not pick the bow")
	return true


## Key up, the buttons, blur, a hidden page and pagehide in the camp run.
func test_input_route_keys_and_buttons() -> bool:
	var run := route4_run("camp_mouse_et")
	var s := func(label: String) -> Dictionary: return route4_step("camp_mouse_et", label)
	# The hand: pointerdown starts the action (attack sets the swing and the cooldown).
	var down := InputRules.pointer_down(true, false, false, false, 1, [0.0, 0.0])
	var hand: Dictionary = s.call("mouse down with the hand")
	check(down.calls[2] == ["beginAction"] and hand.swing > 0.0 and hand.action_cooldown > 0.0 and hand.focus == "game" and hand.input_mode == "mouse",
		"mouse down with the hand: beginAction swings, the canvas has the focus")
	# The bow by Space: key up is endAction, which shoots.
	var held: Dictionary = s.call("Space held 0.5 s with the bow")
	var go: Dictionary = s.call("Space let go")
	var up := InputRules.key_up(held.keys, "Space")
	same([up.calls, up.keys.Space], [[["endAction"]], false], "the module's Space up")
	check(held.charge != null and held.charge.time > 0.4 and go.charge == null and go.arrows_fired == held.arrows_fired + 1 and go.keys.Space == false,
		"Space up with the bow drawn shoots one arrow")
	# The events the script dispatched, read in the same call as the dispatch.
	var by_kind := {}
	for e in run.dispatches:
		by_kind[e.kind] = e
	var cases := {"blur": InputRules.blur(), "hidden": InputRules.visibility_change(true), "shown": InputRules.visibility_change(false),
		"pagehide": InputRules.page_hide(), "pointercancel": InputRules.pointer_cancel()}
	for kind in cases:
		var e: Dictionary = by_kind[kind]
		var r: Dictionary = cases[kind]
		var want := {"keys": e.before.keys, "charge": e.before.charge, "last": e.before.last}
		for k in ["keys", "charge", "last"]:
			if r.has(k):
				want[k] = r[k]
		same([e.after.keys, e.after.charge, e.after.last, e.after.save_writes - e.before.save_writes, e.after.paused],
			[want.keys, want.charge, want.last, r.calls.count(["save"]), e.before.paused], kind + " as the module says")
	check(by_kind.blur.before.charge != null and by_kind.pointercancel.before.charge != null, "blur and pointercancel came while the bow was drawn")
	# After the blur and after the cancel, letting go shoots nothing.
	var after_blur: Dictionary = s.call("Space let go after the blur")
	var after_cancel: Dictionary = s.call("mouse up after the cancel")
	var bow_down: Dictionary = s.call("mouse down with the bow")
	check(after_blur.arrows_fired == go.arrows_fired and after_cancel.arrows_fired == go.arrows_fired, "no arrow after a blur or a cancel")
	check(bow_down.charge != null, "mouse down with the bow draws it")
	var arrow: Dictionary = s.call("mouse up: the arrow")
	check(arrow.arrows_fired == go.arrows_fired + 1 and InputRules.pointer_up() == [["endAction"]], "mouse up with the bow drawn shoots one arrow")
	# A hidden page empties the keys: Simm stops although W is still down.
	var w: Dictionary = s.call("W held")
	var hidden: Dictionary = s.call("page hidden while W is held")
	var later: Dictionary = s.call("0.4 s later")
	var start: Dictionary = s.call("A: the save continues")
	check(w.x < start.x and later.x == hidden.x and later.y == hidden.y and hidden.keys.is_empty(), "W walks; after the hidden page Simm stands with W still down")
	var let_go: Dictionary = s.call("W let go")
	same(let_go.keys, {"KeyW": false}, "W up after the hidden page leaves KeyW false in the table")
	return true


## The chest menu and the whale game, through options_rules (pad and keys) and
## input_rules (key up), against the browser.
func test_input_route_chest_and_whale() -> bool:
	var c := func(label: String) -> Dictionary: return route4_step("cave_chest_en", label)
	var w := func(label: String) -> Dictionary: return route4_step("whale_et", label)
	var p := opt_page(STATES4.chest)
	p.pad_read_at = 980.0
	p.pad_frame([Options.PAD_RT], [0, 0, 0, 0], 1000.0)
	check(c.call("A: the chest menu").menu == "chest" and c.call("RT held in the chest menu").whale_held == true and p.whale_held,
		"RT in the chest menu sets the whale's hold, in 0.6 and in the module")
	p.pad_frame([], [0, 0, 0, 0], 1100.0)
	check(c.call("RT let go").whale_held == false and not p.whale_held, "RT let go clears it")
	p.events.clear()
	p.pad_frame([Options.PAD_X], [0, 0, 0, 0], 1200.0)
	var before: Dictionary = c.call("RT let go")
	var after: Dictionary = c.call("X: the focused stack")
	check(calls_of(p, ["store"]) == [["transferFocusedStack"]] and before.focus_key == "in:wood" and before.inventory.wood == 12 and after.inventory.wood == 0
		and after.save_writes == before.save_writes + 1, "X moves the focused stack: 12 wood into the chest, one save")
	check(c.call("Escape").menu == null, "Escape closes the chest menu")
	# The whale game.
	var ready := opt_page(STATES4.whale_ready)
	ready.pad_read_at = 980.0
	ready.pad_frame([Options.PAD_A], [0, 0, 0, 0], 1000.0)
	check(calls_of(ready, ["store"]) == [["activateMenu"]] and w.call("A: the whale menu").whale.status == "ready" and w.call("A: the game starts").whale.status == "playing",
		"A presses the start button: the game is playing")
	var playing := opt_page(STATES4.whale_playing)
	playing.pad_read_at = 980.0
	playing.pad_frame([Options.PAD_A], [0, 0, 0, 0], 1000.0)
	var a_game: Dictionary = w.call("A during the game")
	check(calls_of(playing, ["store"]).is_empty() and playing.input_mode == "pad" and a_game.whale.status == "playing" and a_game.menu == "whale",
		"A during the game presses nothing")
	var enter_p := opt_page(STATES4.whale_playing)
	enter_p.key("Enter")
	var enter: Dictionary = w.call("Enter during the game")
	check(calls_of(enter_p, ["store", "scroll"]) == [["activateMenu"]] and enter.whale.status == "playing" and enter.menu == "whale",
		"Enter during the game calls activateMenu, which finds no shown button (the start button is hidden)")
	var rt_p := opt_page(STATES4.whale_playing)
	rt_p.pad_read_at = 980.0
	rt_p.pad_frame([Options.PAD_RT], [0, 0, 0, 0], 1000.0)
	var rt: Dictionary = w.call("RT held 0.5 s")
	var rt_go: Dictionary = w.call("RT let go 0.5 s")
	check(rt_p.whale_held and rt.whale_held and rt.whale.marker > enter.whale.marker and not rt_go.whale_held and rt_go.whale.marker < rt.whale.marker,
		"RT held raises the marker, let go it falls")
	var sp := opt_page(STATES4.whale_playing)
	var prevented := sp.key("Space")
	var space: Dictionary = w.call("Space held 0.5 s")
	var space_go: Dictionary = w.call("Space let go")
	var up := InputRules.key_up(space.keys, "Space")
	check(sp.whale_held and prevented and calls_of(sp, ["store", "scroll"]).is_empty() and space.whale_held and space.whale.marker > rt_go.whale.marker,
		"Space held raises the marker and presses nothing")
	check(up.whale_held == false and not space_go.whale_held and space_go.whale.marker < space.whale.marker, "Space up lets go of the whale")
	var esc: Dictionary = w.call("Escape")
	check(esc.menu == null and esc.whale.status == "playing", "Escape closes the menu and leaves the game object as it was (status still playing)")
	return true


# ---------- Fifth slice: localization and accessibility ----------

var _table5 = null

func table5():
	if _table5 == null:
		_table5 = I18n.Table.new(golden5.get("table", []))
	return _table5


func test_i18n_golden_present() -> bool:
	var counts := {"table": 584, "order": 584, "table_cases": 584, "contains": 250, "tr_cases": 76, "game_texts": 384,
		"other_calls": 12, "data_texts": 337, "nested_strings": 0, "localized_data": 3, "language": 6, "repeated_keys": 3}
	for k in counts:
		var n: int = golden5.get(k, []).size()
		check(n == counts[k], "%d %s recorded (%d)" % [counts[k], k, n])
	var c: Dictionary = golden5.get("counts", {})
	same(c, {"table": 584, "literal_calls": 357, "template_calls": 27, "other_calls": 12, "game_same": 2, "game_et_letters": 0,
		"game_left_words": 6, "data_texts": 337, "data_same": 109, "data_et_letters": 0, "data_left_words": 31, "table_self": 584, "contains": 250},
		"the golden file's counts")
	check(str(golden5.get("node", "")).begins_with("v22."), "the golden file names Node 22 (%s)" % golden5.get("node"))
	return true


func test_i18n_sources_unchanged() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html"]:
		check(FileAccess.get_sha256(root.path_join(f)) == golden5.sources.get(f), f + " is the 0.6 file the golden file read")
		check(golden5.sources.get(f) == golden4.sources.get(f), f + ": the same file as the fourth slice's golden file")
	var i18n := FileAccess.get_file_as_string(root.path_join("src/i18n.js"))
	var lines := i18n.split("\n")
	check(lines[525].begins_with("const phrasePattern=new RegExp('(?<![\\\\p{L}])(?:'+Object.keys(english).sort((a,b)=>b.length-a.length)"),
		"i18n.js:526 builds the phrase pattern: no letter before, keys longest first, no letter after")
	check(lines[525].ends_with("+')(?![\\\\p{L}])','gu');"), "i18n.js:526 ends with the no-letter-after test and the flags g and u")
	check(lines[534].contains("source.split(/(<[^>]*>)/g).map(part=>part.startsWith('<')?part:part.replace(phrasePattern,key=>english[key]))"),
		"i18n.js:535 cuts at tags and keeps every piece that starts with '<'")
	check(lines[535].contains("translations.size>%d" % I18n.CACHE_LIMIT), "i18n.js:536 clears the cache past %d texts" % I18n.CACHE_LIMIT)
	for rk in golden5.repeated_keys:
		var n := i18n.count("\"%s\":" % rk[0])
		check(n == int(rk[1]), "%s is written %d times in the table (%d)" % [rk[0], rk[1], n])
	return true


func test_table_and_order_match_browser() -> bool:
	var t = table5()
	check(t.keys.size() == 584 and t.english.size() == 584, "584 phrases")
	same(t.order, golden5.order, "the keys longest first, the table's order kept between keys of the same length")
	same(t.contained_pairs(), golden5.contains, "the 250 pairs where one key holds another")
	var bad := 0
	for c in golden5.table_cases:
		if t.tr_text(c[0], "en") != c[1] or t.tr_text(c[0], "et") != c[0]:
			bad += 1
	check(bad == 0, "each of the 584 phrases alone gives its English text and stays as it is in Estonian (%d differ)" % bad)
	var own := 0
	for c in golden5.table_cases:
		if c[2]:
			own += 1
	check(own == 584, "in 0.6 each phrase alone gives exactly its own table entry (%d)" % own)
	check(t.by_first.size() > 0 and t.order[0].length() >= t.order[583].length(), "the first key is the longest")
	return true


func tr5(c: Dictionary, lang: String) -> String:
	var t = table5()
	var v = c.value
	if v is Dictionary and v.get("undefined", false):
		v = null
	if v is Array:
		return t.tr_parts(v, c.args, lang)
	return t.tr_text(v, lang)


func test_tr_cases_match_browser() -> bool:
	var t = table5()
	for c in golden5.tr_cases:
		var en := tr5(c, "en")
		check(en == c.en, "English: " + c.label)
		check(tr5(c, "et") == c.et, "Estonian: " + c.label)
		# The look at the English result, from the text tr joins first.
		var source: String = tr5(c, "et")
		same(t.judge(source, en), c.look, "the look at " + c.label)
	return true


func game_text5(g: Dictionary, lang: String) -> String:
	var t = table5()
	if g.kind == "literal":
		return t.tr_text(g.source, lang)
	var args: Array = []
	for i in g.parts.size() - 1:
		args.append(g.filled)
	return t.tr_parts(g.parts, args, lang)


func test_game_texts_match_browser() -> bool:
	var t = table5()
	var bad_en := 0
	var bad_et := 0
	var bad_judge := 0
	var left := 0
	for g in golden5.game_texts:
		var en := game_text5(g, "en")
		if en != g.en:
			bad_en += 1
			check(false, "game.js:%d in English: %s" % [g.line, JSON.stringify(en)])
		if game_text5(g, "et") != g.et:
			bad_et += 1
		var source: String = g.source if g.kind == "literal" else ""
		if g.kind == "template":
			var args: Array = []
			for i in g.parts.size() - 1:
				args.append(g.filled)
			source = t.tr_parts(g.parts, args, "et")
		var j: Dictionary = t.judge(source, en)
		if diff(j, {"same": g.same, "et_letters": g.et_letters, "left_words": g.left_words}) != "":
			bad_judge += 1
		if not j.left_words.is_empty():
			left += 1
	check(bad_en == 0, "all 384 texts game.js passes to tr come out in English as in 0.6 (%d differ)" % bad_en)
	check(bad_et == 0, "all 384 stay as written in Estonian (%d differ)" % bad_et)
	check(bad_judge == 0, "the module's look at each result is the golden file's (%d differ)" % bad_judge)
	check(left == 6, "6 English results keep a source word of three letters or more that no English text uses (%d)" % left)
	return true


func test_data_texts_match_browser() -> bool:
	var t = table5()
	var bad := 0
	var bad_judge := 0
	var ids := 0
	var ids_changed := 0
	for d in golden5.data_texts:
		if t.tr_text(d.source, "en") != d.en or t.tr_text(d.source, "et") != d.source:
			bad += 1
		if diff(t.judge(d.source, d.en), {"same": d.same, "et_letters": d.et_letters, "left_words": d.left_words}) != "":
			bad_judge += 1
		if ["id", "branch", "requires", "gear", "output", "item", "icon"].has(d.field):
			ids += 1
			if d.en != d.source:
				ids_changed += 1
	check(bad == 0, "the 337 strings of model.js that localizedData translates come out as in 0.6 (%d differ)" % bad)
	check(bad_judge == 0, "the module's look at each is the golden file's (%d differ)" % bad_judge)
	check(ids == 170 and ids_changed == 0, "170 of them are identifiers or icons, which go through tr too and none changes (%d, %d changed)" % [ids, ids_changed])
	return true


func test_localized_data_matches_browser() -> bool:
	var t = table5()
	var source := {"id": "x", "name": "IDA", "count": 3, "cost": {"wood": 2}, "list": ["IDA"], "inner": {"name": "IDA"}}
	var c0: Dictionary = golden5.localized_data[0]
	var reads: Array = []
	for lang in ["et", "en", "et"]:
		var rec: Dictionary = t.localized(source, lang)
		reads.append([lang, rec.name, rec.id, rec.count])
	same(reads, c0.reads, "a record read in Estonian, English and Estonian again")
	var en: Dictionary = t.localized(source, "en")
	same(en.keys(), c0["keys"], "the same fields in the same order")
	check(is_same(en.cost, source.cost) == c0.cost_same_object and is_same(en.list, source.list) == c0.list_same_object,
		"fields that are not strings are the same objects")
	check(en.inner.name == c0.inner_name_en and en.list[0] == c0.list_en, "strings inside them are not translated (%s, %s)" % [en.inner.name, en.list[0]])
	var arr: Array = t.localized([{"name": "IDA"}, {"name": "L\u00d5UNA"}], "en")
	var arr_et: Array = t.localized([{"name": "IDA"}, {"name": "L\u00d5UNA"}], "et")
	same([arr[0].name, arr[1].name], golden5.localized_data[1].en, "an array of records, in English")
	same([arr_et[0].name, arr_et[1].name], golden5.localized_data[1].et, "an array of records, in Estonian")
	var o: Dictionary = t.localized({"a": "IDA", "b": "Kirves"}, "en")
	same([o.a, o.b], golden5.localized_data[2].en, "a record of strings")
	check(str(c0.writable) == "throws", "in 0.6 writing a translated field throws (a getter with no setter, in a module); the module returns plain copies")
	return true


func test_i18n_language_and_cache() -> bool:
	for c in golden5.language:
		check(Options.set_language_value(c["set"]) == c.language and c.stored == [["simm-language", c.language]],
			"setLanguage(%s) gives and stores %s" % [JSON.stringify(c["set"]), c.language])
	var k: Dictionary = golden5.cache
	check(k.same_with_cache and k.same_after_clear and k.limit_in_source, "in 0.6 the cache gives the same results warm and after it is cleared")
	return true


func game_text_at5(line: int) -> Array:
	return golden5.game_texts.filter(func(g): return int(g.line) == line)


func test_i18n_findings() -> bool:
	var t = table5()
	var fuel: Array = game_text_at5(277)
	check(fuel.size() == 1 and fuel[0].kind == "template" and fuel[0].left_words == ["Lisa", "puit"],
		"game.js:277: the fire's fuel button keeps 'Lisa 1 puit' in English")
	check(t.english.has("Lisa 1 puit \u00b7 s\u00fc\u00fcta tuli") and not t.english.has("Lisa 1 puit"),
		"the table has 'Lisa 1 puit \u00b7 s\u00fc\u00fcta tuli' but no 'Lisa 1 puit'")
	check(t.tr_parts(["Lisa 1 puit \u00b7 K\u00fctust: ", " s"], [30], "en") == "Lisa 1 puit \u00b7 Fuel: 30 s", "so 30 s of fuel reads 'Lisa 1 puit \u00b7 Fuel: 30 s'")
	var help: Array = game_text_at5(310)
	check(help.size() >= 2 and help.filter(func(g): return g.same).size() == 2, "game.js:310: the help page's two headings stay Estonian (G7-27)")
	var names: Array = (game_text_at5(289) + game_text_at5(290)).filter(func(g): return not g.left_words.is_empty())
	check(names.size() == 2 and names.all(func(g): return g.left_words == ["Eesti"]), "game.js:289 and :290 keep 'Eesti', the language's own name")
	var crop: Array = game_text_at5(580).filter(func(g): return not g.left_words.is_empty())
	check(crop.size() == 1 and crop[0].left_words == ["min"] and crop[0].kind == "template", "game.js:580 keeps 'min', which is also English")
	check(t.tr_text("<3 IDA", "en") == "<3 IDA" and t.tr_text("a < IDA", "en") == "a < EAST",
		"a text that starts with '<' and has no '>' is kept whole; a '<' later in a text is not")
	check(t.tr_text("IDAIDA", "en") == "IDAIDA" and t.tr_text("IDA1", "en") == "EAST1", "a letter next to a phrase stops it; a digit does not")
	var same_data: Array = golden5.data_texts.filter(func(d): return d.same)
	check(same_data.filter(func(d): return d.field == "name" and d["set"] == "npcData").size() == 6, "the six NPC names stay as they are")
	check(same_data.size() == 109 and same_data.all(func(d): return d.field != "name" or d["set"] == "npcData"),
		"the other 103 strings that stay are identifiers")
	var other: Array = golden5.other_calls.map(func(o): return int(o.line))
	same(other, [22, 22, 23, 59, 123, 228, 262, 480, 605, 809, 826, 828], "12 tr calls with a non-literal argument, at the lines listed")
	return true


# The browser route.

func route5_run(id: String) -> Dictionary:
	for r in route5.get("runs", []):
		if r.id == id:
			return r
	return {}


func route5_step(id: String, label: String) -> Dictionary:
	for s in route5_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


func route5_save(change: String) -> Dictionary:
	var raw := ""
	for c in golden.title_cases:
		if c.id == "save_pad_a":
			raw = c.raw
	var st: Dictionary = JSON.parse_string(raw).state
	if change == "bench":
		st.inventory["herbs"] = 2
	return st


func data5(set_name: String, field: String) -> Array:
	return golden5.data_texts.filter(func(d): return d["set"] == set_name and d.field == field)


func test_a11y_route_present() -> bool:
	check(str(route5.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route5.get("chromium"))
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html"]:
		check(route5.get("sources", {}).get(f) == golden5.sources.get(f), f + ": the browser runs read the file the golden file read")
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	check(FileAccess.get_sha256(root.path_join("src/style.css")) == route5.sources.get("src/style.css"), "src/style.css is the file the route read")
	same(route5.get("runs", []).map(func(r): return r.id), ["title_reduced_en", "bench_et", "bench_en", "fire_en", "fire_et"], "5 browser runs")
	var steps := 0
	for r in route5.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
	check(steps == 30, "30 recorded steps (%d)" % steps)
	return true


## The static copy: each text node, label and title on the title, and the page
## title, in English is tr() of the same node in Estonian.
func test_a11y_static_copy() -> bool:
	var t = table5()
	var pairs := [[route5_step("title_reduced_en", "a click on Eesti"), route5_step("title_reduced_en", "the title in English, reduced motion on")],
		[route5_step("title_reduced_en", "a click on Eesti"), route5_step("title_reduced_en", "a click on English")],
		[route5_step("bench_et", "the title, reduced motion off"), route5_step("bench_en", "the title, reduced motion off")]]
	var texts := 0
	var attrs := 0
	var days := 0
	for p in pairs:
		var et: Dictionary = p[0]
		var en: Dictionary = p[1]
		check(et.texts.size() == 59 and en.texts.size() == 59, "59 text nodes on the title in each language")
		for i in mini(et.texts.size(), en.texts.size()):
			texts += 1
			var day_re := RegEx.create_from_string("^Day (\\d+)$")
			var m := day_re.search(en.texts[i])
			if m and et.texts[i] == Hud.clock(0.0, int(m.get_string(1)), "et").day and en.texts[i] == Hud.clock(0.0, int(m.get_string(1)), "en").day:
				days += 1
				continue
			check(t.tr_text(et.texts[i], "en") == en.texts[i], "text node %d: %s" % [i, JSON.stringify(en.texts[i])])
		check(et.elements.size() == en.elements.size(), "the same elements in both languages")
		for i in mini(et.elements.size(), en.elements.size()):
			var a: Dictionary = et.elements[i]
			var b: Dictionary = en.elements[i]
			for f in ["label", "title"]:
				if a[f] != null:
					attrs += 1
					check(b[f] == t.tr_text(a[f], "en"), "%s %s: %s" % [a.tag, f, JSON.stringify(b[f])])
		check(en.title == t.tr_text(et.title, "en") and en.title != et.title, "the page title in English is tr() of the Estonian one")
		check(et.lang == "et" and en.lang == "en", "the page language follows the game's")
	check(texts == 177, "177 text nodes compared (%d)" % texts)
	check(days == 3, "3 of them are the day label, which updateHUD writes in each language without tr (hud_rules.gd clock) (%d)" % days)
	check(attrs > 30, "%d labels and titles compared" % attrs)
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	check(FileAccess.get_file_as_string(root.path_join("src/index.html")).contains("<html lang=\"%s\">" % A11y.HTML_LANG), "index.html starts with lang=\"et\"")
	check(A11y.page_lang("en", false) == "et" and A11y.page_lang("en", true) == "en", "the module's page language before and after")
	var canvas: Dictionary = route5_step("title_reduced_en", "the title in English, reduced motion on").canvases[0]
	check(canvas.id == "game" and canvas.tabindex == "0" and canvas.label == t.tr_text("WASD liigu, E tegutse, t\u00fchik t\u00f6\u00f6riist, I seljakott, B ehita, K oskused.", "en"),
		"the play area is a focusable canvas whose label is the keys, translated (%s)" % canvas.label)
	return true


func shown5(st: Dictionary) -> Array:
	return st.elements.filter(func(e): return e.shown)


func test_a11y_menus() -> bool:
	var t = table5()
	var tool_rows: Array = data5("tools", "name")
	var tool_ids: Array = tool_rows.map(func(d): return d.id)
	var names := {"en": {}, "et": {}}
	for d in golden5.data_texts:
		if d["set"] == "names":
			names.en[d.field] = d.en
			names.et[d.field] = d.source
	var skill_names := {"en": {}, "et": {}}
	for d in data5("skills", "name"):
		skill_names.en[d.id] = d.en
		skill_names.et[d.id] = d.source
	var tabs_seen := 0
	var slots_seen := 0
	var locked_seen := 0
	for r in route5.runs:
		var st0: Dictionary = route5_save("bench" if r.id.begins_with("bench") else "")
		for s in r.steps:
			var lang: String = s.language
			var sh := shown5(s)
			# Tabs.
			var tabs: Array = sh.filter(func(e): return e.role == "tab").map(func(e): return {"role": e.role, "selected": e.selected, "tabindex": e.tabindex, "text": e.text})
			same(tabs, A11y.tabs(s.menu, t, lang), "%s %s: the menu tabs" % [r.id, s.label])
			tabs_seen += tabs.size()
			# Tool slots, when the hotbar is shown.
			var slots: Array = sh.filter(func(e): return e.cls != null and e.cls.begins_with("tool-slot")).map(func(e): return {"cls": e.cls, "label": e.label, "title": e.title, "pressed": e.pressed})
			if not slots.is_empty():
				var shown_names: Array = tool_rows.map(func(d): return d.en if lang == "en" else d.source)
				same(slots, A11y.tool_slots(tool_ids, shown_names, st0.tools, int(s.tool)), "%s %s: the tool slots" % [r.id, s.label])
				slots_seen += slots.size()
				# A locked tool is still a button that can be pressed, with no aria-disabled.
				for e in sh.filter(func(e): return e.cls != null and e.cls.begins_with("tool-slot") and e.cls.contains("locked")):
					locked_seen += 1
					check(e.disabled == false and e.aria_disabled == null, "%s %s: a locked tool slot not disabled" % [r.id, s.label])
			# Language buttons on the title.
			for e in s.elements.filter(func(e): return e.language != null):
				check(e.pressed == A11y.language_pressed(s.language)[e.language], "%s %s: the %s button's aria-pressed" % [r.id, s.label, e.language])
			# The hearts.
			var hearts: Array = s.elements.filter(func(e): return e.id == "hearts")
			var prot: Array = s.elements.filter(func(e): return e.id == "protectionStatus")
			if s.started and hearts.size() == 1:
				var h: int = hearts[0].text.count("\u2665")
				var inv := 1.0 if (prot.size() == 1 and prot[0].text != "") else 0.0
				check(hearts[0].label == Hud.hearts_label(float(h), 5, inv, lang) and hearts[0].text == Hud.hearts_text(float(h), 5),
					"%s %s: the hearts' label (%s)" % [r.id, s.label, hearts[0].label])
			# Live regions.
			for e in s.elements.filter(func(e): return e.role == "status" or e.live != null):
				check(A11y.STATUS_IDS.has(e.id) or A11y.STATUS_CLASSES.has(e.cls), "%s %s: role status on %s" % [r.id, s.label, e.id if e.id else e.cls])
				check((e.live == "polite") == A11y.LIVE_POLITE.has(e.id) and (e.live == null or e.live == "polite"), "%s %s: aria-live on %s" % [r.id, s.label, e.id])
			check(s.elements.filter(func(e): return e.role == "tabpanel").is_empty(), "%s %s: no tabpanel role" % [r.id, s.label])
	check(tabs_seen == 48, "48 shown tabs compared: six for each of the four main menus opened in the two bench runs (%d)" % tabs_seen)
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	check(FileAccess.get_file_as_string(root.path_join("src/model.js")).split("\n")[2] == "export const STACK_SIZE = %d;" % A11y.STACK_SIZE
		and FileAccess.get_file_as_string(root.path_join("src/game.js")).contains("for(let n=v;n>0;n-=STACK_SIZE)"),
		"model.js:3 sets a stack at %d and game.js:69 makes one bag slot per stack" % A11y.STACK_SIZE)
	check(slots_seen == 180, "180 shown tool slots compared: six in each of the 30 steps (%d)" % slots_seen)
	check(locked_seen == 120, "120 shown locked tool slots: four in each of the 30 steps (%d)" % locked_seen)
	for lang in ["et", "en"]:
		var bench: Dictionary = route5_step("bench_" + lang, "A: the bench")
		var recipes: Array = shown5(bench).filter(func(e): return e.recipe != null)
		check(recipes.size() == 17, "%s: 17 recipes at the bench (%d)" % [lang, recipes.size()])
		check(recipes.all(func(e): return e.aria_disabled == ("false" if e.available == "true" else "true")), "%s: aria-disabled is the opposite of data-available on each recipe" % lang)
		var open_ones: Array = recipes.filter(func(e): return e.available == "true").map(func(e): return e.recipe)
		check(open_ones == ["fiber"], "%s: with 2 herbs only plant fibre can be made (%s)" % [lang, open_ones])
		same(A11y.recipe_attrs(""), {"aria_disabled": "false", "available": "true"}, "the module's attributes with no reason")
		var owned: Array = recipes.filter(func(e): return e.recipe == "axe")
		check(owned.size() == 1 and A11y.recipe_attrs("owned").aria_disabled == owned[0].aria_disabled, "%s: the owned stone axe is aria-disabled" % lang)
		for e in shown5(bench).filter(func(e): return e.filter != null):
			check(e.pressed == A11y.filter_pressed(e.filter, "all"), "%s: the %s filter's aria-pressed" % [lang, e.filter])
		var state_line: Array = shown5(bench).filter(func(e): return e.cls == "recipe-state")
		check(state_line.size() == 1 and state_line[0].role == "status" and state_line[0].text == t.tr_text("Valmis meisterdamiseks", lang),
			"%s: the recipe's state line has role status: %s" % [lang, state_line[0].text if state_line.size() == 1 else ""])
		var bag: Dictionary = route5_step("bench_" + lang, "View: the bag")
		var labels: Array = shown5(bag).filter(func(e): return e.cls != null and e.cls.begins_with("inv-slot")).map(func(e): return e.label)
		same(labels, A11y.bag_labels(route5_save("bench").inventory, names[lang]), "%s: the bag slots' labels" % lang)
		var feedback: Array = shown5(bag).filter(func(e): return e.id == "bagFeedback")
		check(feedback.size() == 1 and feedback[0].role == "status" and feedback[0].live == "polite", "%s: the bag's feedback line is a polite live region" % lang)
		var skills: Array = shown5(route5_step("bench_" + lang, "RB four times: the skills")).filter(func(e): return e.skill != null)
		check(skills.size() == 13, "%s: 13 skill buttons" % lang)
		check(skills.all(func(e): return e.label == skill_names[lang][e.skill]), "%s: each skill's aria-label is its name" % lang)
	return true


func test_a11y_focus_and_motion() -> bool:
	var focused := 0
	var hidden := 0
	for r in route5.runs:
		for s in r.steps:
			var f = s.focus
			if f.tag == "canvas" or f.tag == "body":
				check(f.outline[0] == A11y.CANVAS_OUTLINE_STYLE, "%s %s: no outline on the %s" % [r.id, s.label, f.tag])
			elif f.cls != null and f.cls.contains("pad-focused"):
				focused += 1
				same(f.outline, A11y.outline(true, f.cls.contains("recipe-choice")), "%s %s: the focus outline" % [r.id, s.label])
			else:
				check(f.outline[0] == "none" and r.id == "title_reduced_en", "%s %s: a clicked button shows no outline" % [r.id, s.label])
			for e in s.pad_focused:
				if e.shown:
					same(e.outline, A11y.outline(true, e.cls.contains("recipe-choice")), "%s %s: a shown pad-focused element has the focus outline" % [r.id, s.label])
				else:
					hidden += 1
					same(e.outline, A11y.outline(false, e.cls.contains("recipe-choice")), "%s %s: a hidden element that keeps the pad focus" % [r.id, s.label])
			var reduce: bool = r.reduced_motion == "reduce"
			check(s.motion.reduce == reduce, "%s %s: matchMedia reads reduced motion %s" % [r.id, s.label, reduce])
			same(s.motion.title_art, [A11y.title_art_animation(reduce)], "%s %s: the title art's animation" % [r.id, s.label])
	check(focused == 12 and hidden == 8, "12 pad focus outlines and 8 hidden pad-focused elements compared (%d, %d)" % [focused, hidden])
	check(route5_step("title_reduced_en", "Tab: the keyboard focus").focus.id == "game", "Tab on the title focuses the play area canvas")
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	var css := FileAccess.get_file_as_string(root.path_join("src/style.css"))
	var css_lines := css.split("\n")
	check(css_lines[1].contains("button:focus-visible,.pad-focused{outline:3px solid #f7d678!important;outline-offset:3px"), "style.css:2: the focus outline with !important")
	check(css_lines[1].contains("canvas{display:block;width:100%;height:100%;image-rendering:pixelated;outline:none"), "style.css:2: canvas{outline:none}")
	check(css_lines[6].contains(".pause-grid button:focus-visible{outline-color:#f6d58b}") and css_lines[6].contains(".pad-focused{outline:3px solid #f2d787!important;outline-offset:2px"),
		"style.css:7: the pause menu's colour and the second pad-focused rule")
	check(css_lines[60].contains("#modal.workbench[data-kind] .recipe .recipe-choice.pad-focused{outline:3px solid #ffe6a1;outline-offset:0"), "style.css:61: the recipe's own outline, no !important")
	check(css.count("prefers-reduced-motion") == 1 and css.contains("@media(prefers-reduced-motion:reduce){.intro-art canvas{animation:none}"), "style.css has one reduced-motion rule, for the title art")
	check(FileAccess.get_file_as_string(root.path_join("src/game.js")).count("matchMedia") == 0, "game.js does not read reduced motion")
	return true


func test_a11y_fuel_text() -> bool:
	var t = table5()
	var re := RegEx.create_from_string("(\\d+) s$")
	for lang in ["en", "et"]:
		for label in ["A: the fire", "B"]:
			var text: String = route5_step("fire_" + lang, label).fuel
			var m := re.search(text)
			var n := int(m.get_string(1)) if m else -1
			check(n == 29 or n == 30, "%s %s: the fire has 29 or 30 s of fuel (%d)" % [lang, label, n])
			check(text == t.tr_parts(["Lisa 1 puit \u00b7 K\u00fctust: ", " s"], [n], lang), "%s %s: the fuel button: %s" % [lang, label, JSON.stringify(text)])
	check(route5_step("fire_en", "A: the fire").focus.id == "fuelButton", "A at the fire opens its menu with the fuel button focused")
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	var line: String = FileAccess.get_file_as_string(root.path_join("src/game.js")).split("\n")[276]
	check(line.contains("fuel.textContent=tr`Lisa 1 puit \u00b7 K\u00fctust: ${Math.ceil(station?.fuel||0)} s`"), "game.js:277 writes the fuel button")
	return true


# ---------- Sixth slice: the gap ledger ----------

func _coverage_text() -> String:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	return FileAccess.get_file_as_string(root.path_join("gameplay/COVERAGE.md"))


func _has_problem(problems: Array, piece: String) -> bool:
	for p in problems:
		if str(p).contains(piece):
			return true
	return false


## The ledger rules on a made-up table, so each kind of mismatch is seen to be found.
func test_gap_rules_made_up() -> bool:
	var text := "\n".join([
		"| ID | Rule | Source | Test | Linux headless | PC |",
		"|---|---|---|---|---|---|",
		"| G9-01 | a | b | c | pass | unknown |",
		"| G9-02 | a | b | c | pass (demo) | unknown |",
		"| G9-03 | a | b | c | proposal, not built | unknown |",
		"| G9-04 | a | b | c | pass (one part left open) | unknown |",
		"| G9-05 | a | b | c | not tested | unknown |",
	])
	var cov := Gap.parse_coverage(text)
	same(cov.order, ["G9-01", "G9-02", "G9-03", "G9-04", "G9-05"], "five rows read, the header and the rule line skipped")
	check(cov.duplicates.is_empty() and cov.bad_width.is_empty(), "no duplicate and no short row")
	var odd := Gap.parse_coverage(text + "\n| G9-05 | a | b | c | pass |\n| G9-07 | a | b | c | pass | unknown |")
	same(odd.duplicates, ["G9-05"], "a row ID twice is found")
	same(odd.bad_width, ["G9-05"], "a row with five cells is found")
	same(Gap.numbering_breaks(odd.order), ["G9-05", "G9-07"], "a repeated and a skipped number are found")
	same(Gap.numbering_breaks(["G9-01", "G9-02", "G8-01", "G9-03"]), [], "numbering runs per package")
	same(Gap.parse_coverage(text + "\n| G10-01 | a | b | c | pass | unknown |").order.back(), "G10-01", "an item with two digits is read too")
	var notes := ["demo"]
	same([Gap.status_class("pass", notes), Gap.status_class("pass (demo)", notes), Gap.status_class("proposal, not built", notes),
		Gap.status_class("pass (one part left open)", notes), Gap.status_class("pass (demo) (and more)", notes), Gap.status_class("not tested", notes)],
		["pass", "method", "proposal", "qualified", "qualified", "qualified"], "the four status classes")
	same(Gap.expand("G4B-01..G4B-03"), ["G4B-01", "G4B-02", "G4B-03"], "a range keeps its zero padding")
	same(Gap.expand("G6-98..G6-101"), ["G6-98", "G6-99", "G6-100", "G6-101"], "a range across 100")
	same(Gap.expand("G4-03..G4-01"), [], "a range that runs backwards is empty")
	same(Gap.expand("G4-01..G5-02"), [], "a range across packages is empty")
	same(Gap.mentioned_ids("see G4-01 to G4-03, G5C-41 and G4-01 to G5-02"), ["G4-01", "G4-02", "G4-03", "G5C-41", "G4-01 to G5-02"],
		"IDs named in text, with ranges written in words expanded")
	var good := {"method_notes": notes, "rows": [
		{"id": "G9-04", "status": "pass (one part left open)", "parts": [{"part": "x", "kind": "rows", "rows": ["G9-01..G9-02"]}]},
		{"id": "G9-05", "status": "not tested", "parts": [{"part": "y", "kind": "open", "note": "nobody yet"},
			{"part": "z", "kind": "here", "test": "test_gap_rules_made_up"}]}]}
	same(Gap.ledger_problems(good, cov, TESTS), [], "a ledger that matches gives no problems")
	same(Gap.counts(good, cov), {"rows_in_coverage": 5, "by_status": {"pass": 1, "method": 1, "proposal": 1, "qualified": 2},
		"parts_by_kind": {"rows": 1, "here": 1, "pc": 0, "art": 0, "family": 0, "design": 0, "measure": 0, "limit": 0, "open": 1}}, "the counts")
	var cases := [
		["a row left out", func(l): l.rows.remove_at(1), "G9-05 qualifies its status but is not in the ledger"],
		["a status changed", func(l): l.rows[0].status = "pass (two parts left open)", "G9-04: the status changed"],
		["a row that passes", func(l): l.rows.append({"id": "G9-01", "status": "pass", "parts": [{"part": "w", "kind": "open", "note": "n"}]}), "G9-01 no longer qualifies its status"],
		["a row listed twice", func(l): l.rows.append(l.rows[0].duplicate(true)), "G9-04 listed twice"],
		["a row not in the table", func(l): l.rows.append({"id": "G9-08", "status": "not tested", "parts": [{"part": "w", "kind": "open", "note": "n"}]}), "G9-08 is not in COVERAGE"],
		["a row with no parts", func(l): l.rows[1].parts.clear(), "G9-05 has no parts"],
		["a part pointing at a proposal", func(l): l.rows[0].parts[0].rows = ["G9-03"], "G9-03 does not pass"],
		["a part pointing at a qualified row that does not pass", func(l): l.rows[0].parts[0].rows = ["G9-05"], "G9-05 does not pass"],
		["a part pointing at a missing row", func(l): l.rows[0].parts[0].rows = ["G9-09"], "G9-09 does not exist"],
		["a part pointing at its own row", func(l): l.rows[0].parts[0].rows = ["G9-04"], "points at itself"],
		["a range across packages", func(l): l.rows[0].parts[0].rows = ["G9-01..G8-02"], "a bad range"],
		["a part naming no rows", func(l): l.rows[0].parts[0].rows = [], "no rows named"],
		["a closing test that does not run", func(l): l.rows[1].parts[1].test = "test_not_here", "no test test_not_here"],
		["an open part with no note", func(l): l.rows[1].parts[0].note = " ", "no note"],
		["a part with no text", func(l): l.rows[1].parts[0].part = "", "a part with no text"],
		["an unknown kind", func(l): l.rows[1].parts[0].kind = "later", "unknown kind later"],
	]
	for c in cases:
		var l: Dictionary = good.duplicate(true)
		c[1].call(l)
		var problems := Gap.ledger_problems(l, cov, TESTS)
		check(_has_problem(problems, c[2]), "%s is found (%s)" % [c[0], JSON.stringify(problems)])
	return true


func test_gap_ledger_present() -> bool:
	check(not ledger.is_empty(), "fixtures/gap_ledger.json is present")
	check(str(ledger.get("about", "")).contains("COVERAGE.md"), "the ledger says what it covers")
	var kinds: Array = ledger.get("kinds", {}).keys()
	kinds.sort()
	var want: Array = Gap.KINDS.duplicate()
	want.sort()
	same(kinds, want, "the ledger explains the nine kinds of part")
	for k in ledger.get("kinds", {}):
		check(str(ledger.kinds[k]).length() >= 20, "kind %s has an explanation" % k)
	same(ledger.get("method_notes", []), ["0.6 behaviour reproduced", "synthetic events", "demo", "direct module test", "opt-in", "opt-in default", "proposal, opt-in"],
		"the seven method notes a pass may carry and still count as a pass")
	var rows: Array = ledger.get("rows", [])
	var parts := 0
	var here: Array = []
	var open_rows := 0
	for entry in rows:
		parts += entry.parts.size()
		var has_open := false
		for part in entry.parts:
			if part.kind == "here":
				here.append(part.test)
			if part.kind == "open":
				has_open = true
		open_rows += int(has_open)
	var c: Dictionary = ledger.get("counts", {})
	check(rows.size() == int(c.get("by_status", {}).get("qualified", -1)), "the counts name the %d listed rows" % rows.size())
	var by_kind := 0
	for k in c.get("parts_by_kind", {}):
		by_kind += int(c.parts_by_kind[k])
	check(by_kind == parts, "the part counts add up to the %d parts (%d)" % [parts, by_kind])
	var by_status := 0
	for k in c.get("by_status", {}):
		by_status += int(c.by_status[k])
	check(by_status == int(c.get("rows_in_coverage", -1)), "the status counts add up to the rows in COVERAGE.md (%d)" % by_status)
	same(here, ["test_gap_menu_branches_unreachable"], "one part is closed in this slice, by test_gap_menu_branches_unreachable")
	for name in here:
		check(TESTS.has(name), "%s runs in this package" % name)
	check(open_rows > 0 and open_rows < rows.size(), "some rows still have an open part (%d of %d)" % [open_rows, rows.size()])
	return true


func test_gap_ledger_matches_coverage() -> bool:
	var text := _coverage_text()
	var cov := Gap.parse_coverage(text)
	check(cov.order.size() >= 500, "COVERAGE.md has its rows (%d)" % cov.order.size())
	check(cov.duplicates.is_empty(), "no row ID twice %s" % [cov.duplicates])
	check(cov.bad_width.is_empty(), "every row has six cells %s" % [cov.bad_width])
	var breaks := Gap.numbering_breaks(cov.order)
	check(breaks.is_empty(), "row numbers run 1, 2, 3 in each package %s" % [breaks])
	var missing: Array = []
	for id in Gap.mentioned_ids(text):
		if not cov.rows.has(id) and not missing.has(id):
			missing.append(id)
	check(missing.is_empty(), "every row ID the file names is a row %s" % [missing])
	var problems := Gap.ledger_problems(ledger, cov, TESTS)
	check(problems.is_empty(), "the ledger accounts for every qualified row (%d problems: %s)" % [problems.size(), JSON.stringify(problems.slice(0, 8))])
	same(Gap.counts(ledger, cov), ledger.get("counts", {}), "the ledger's counts match COVERAGE.md")
	var order: Array = []
	for entry in ledger.get("rows", []):
		order.append(entry.id)
	var want: Array = []
	for id in cov.order:
		if Gap.status_class(cov.rows[id][Gap.STATUS_COLUMN], ledger.get("method_notes", [])) == "qualified":
			want.append(id)
	same(order, want, "the ledger lists the qualified rows in COVERAGE.md's order")
	check(cov.rows.get("G5C-41", [""])[Gap.STATUS_COLUMN] == "pass (source check in GAME-007)", "G5C-41 now passes by the source check")
	check(cov.rows.get("G5C-41", ["", "", "", ""])[3].contains("test_gap_menu_branches_unreachable"), "G5C-41 names the test that closes it")
	return true


## G5C-41: the fire, furnace, craft and build branches of openModal are never
## reached, read from game.js itself.
func test_gap_menu_branches_unreachable() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	var path := root.path_join("src/game.js")
	check(FileAccess.get_sha256(path) == golden5.sources.get("src/game.js"), "game.js is the 0.6 file the fifth slice recorded")
	var src := FileAccess.get_file_as_string(path)
	var lines := src.split("\n")
	check(lines.size() > 340, "game.js has its lines (%d)" % lines.size())
	if lines.size() <= 340:
		return true
	check(lines[220] == "const workbenchKinds=['craft','build','fire','furnace'];", "game.js:221: the four workbench kinds")
	var defs := 0
	var reads := 0
	var others: Array = []
	for m in RegEx.create_from_string("workbenchKinds(.{0,10})").search_all(src):
		var after := m.get_string(1)
		if after.begins_with("=['craft'"):
			defs += 1
		elif after.begins_with(".includes("):
			reads += 1
		else:
			others.append(m.get_string(0))
	check(defs == 1 and others.is_empty(), "the list is set once and only read after that (%s)" % [others])
	check(reads == 7, "seven reads of the list, all .includes (%d)" % reads)
	check(lines[271].begins_with("function renderWorkbench(kind,content){if(!workbenchKinds.includes(kind))return false;"),
		"game.js:272: renderWorkbench returns false only for a kind outside the list")
	check(lines[280] == "}" and lines[282].begins_with("function openModal(kind){"), "renderWorkbench ends at :281 and openModal starts at :283")
	var body := "\n".join(lines.slice(271, 281))
	var said: Array = []
	for m in RegEx.create_from_string("\\breturn\\b[^;]*;").search_all(body):
		said.append(m.get_string(0))
	same(said, ["return false;", "return i<0?100: i;", "return rank(a.id)-rank(b.id);", "return true;"],
		"renderWorkbench's four returns: false for other kinds, two inside the recipe sort, true at the end")
	check(body.contains("candidates.sort((a,b)=>{const rank=id=>{const i=basicRecipeOrder.indexOf(id);return i<0?100: i;};return rank(a.id)-rank(b.id);})"),
		"the two middle returns belong to the recipe sort's comparator")
	check(body.count("throw") == 0, "renderWorkbench throws nothing itself")
	check(lines[279].ends_with("if(list[0])showRecipeDetail(list[0],kind);return true;"), "game.js:280: the last statement returns true")
	var calls: Array = []
	for m in RegEx.create_from_string("renderWorkbench\\(").search_all(src):
		calls.append(src.substr(0, m.get_start()).count("\n") + 1)
	same(calls, [272, 289], "renderWorkbench is defined at :272 and called only at :289")
	check(lines[288].begins_with("  if(renderWorkbench(kind,content)){}else if(kind==='language'){"),
		"game.js:289: a true result ends the branch chain with an empty block")
	var assign := RegEx.create_from_string("(?<![.\\w])kind\\s*=(?!=)")
	var changed := 0
	for i in range(283, 288):
		if assign.search(lines[i]) != null:
			changed += 1
	check(changed == 0, "openModal does not change kind before :289 (%d lines do)" % changed)
	check(lines[310] == "  }else if(kind==='fire'||kind==='furnace'){", "game.js:311: the fire and furnace branch")
	check(lines[321] == "  }else if(kind==='craft'&&!nearBench()){", "game.js:322: the craft branch away from a bench")
	check(lines[325] == "  else{" and lines[326].begins_with("    if(kind==='build')"), "game.js:326-327: the last branch, with its build text")
	return true


# ---------- Seventh slice: the other menus and the pause menu's scroll ----------

const RUNS7 := ["menus_en", "menus_et", "npc_en", "npc_et", "chest_en", "whale_et", "short_pause_en", "map_false_en"]
const DPAD := [12, 13, 14, 15]


func route7_run(id: String) -> Dictionary:
	for r in route7.get("runs", []):
		if r.id == id:
			return r
	return {}


## The runs with 0.6's own state; map_false_en keeps the fifth slice's save edit.
func runs7() -> Array:
	return route7.get("runs", []).filter(func(r): return r.id != "map_false_en")


func route7_step(id: String, label: String) -> Dictionary:
	for s in route7_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


## The pad buttons pressed before each recorded step, one list per step.
func presses7(r: Dictionary) -> Array:
	var out: Array = []
	var now: Array = []
	for x in r.inputs:
		if x[0] == "record":
			out.append(now)
			now = []
		elif x[0] == "pad" and not x[1].is_empty():
			now.append_array(x[1].map(func(b): return int(b)))
	return out


## A menu button's key as the route's menuIds writes it.
func key7(e: Dictionary):
	for f in ["id", "language", "key", "skill"]:
		if e.get(f) != null:
			return e[f]
	return null


func test_menus_route_present() -> bool:
	check(str(route7.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route7.get("chromium"))
	for f in ["src/game.js", "src/i18n.js", "src/model.js", "src/index.html", "src/style.css"]:
		check(route7.get("sources", {}).get(f) == route5.get("sources", {}).get(f), f + ": the seventh slice's runs read the file the fifth slice's runs read")
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	check(FileAccess.get_sha256(root.path_join("gameplay/GAME-007/fixtures/browser_saves.json")) == route7.get("sources", {}).get("gameplay/GAME-007/fixtures/browser_saves.json"),
		"the prepared saves come from this package's browser_saves.json")
	same(route7.get("runs", []).map(func(r): return r.id), RUNS7, "8 browser runs")
	var steps := 0
	var shots: Array = []
	for r in route7.get("runs", []):
		steps += r.steps.size()
		if r.id != "map_false_en":
			check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
		check(r.inputs.all(func(x): return x[0] == "pad" or x[0] == "record"), r.id + ": the synthetic pad only, no keyboard and no clicks")
		var want: Array = [1280, 360] if r.id == "short_pause_en" else [1280, 720]
		same(r.viewport, want, r.id + ": the window size")
		for s in r.steps:
			same(s.window, want, "%s %s: the page's window size" % [r.id, s.label])
		check(r.steps[0].label == "A: the save continues" and r.steps[0].started and r.steps[0].menu == null, r.id + ": A continues the save first")
		shots.append_array(r.shots)
	check(steps == 69, "69 recorded steps (%d)" % steps)
	same(shots, ["g7_38_map_english.png", "g7_39_language_list_english.png", "g7_40_npc_english.png", "g7_41_pause_short_window_scrolled.png"], "4 screenshots")
	for f in shots:
		check(FileAccess.file_exists("res://evidence/" + f), "evidence/%s is in the package" % f)
	var cjs := FileAccess.get_file_as_string("res://fixtures/menus_route.cjs")
	check(cjs.count("s.interior = null;") == 2 and cjs.count("s.interior = false;") == 1, "the route's save edits set interior to null, as 0.6 does, except in the last run")
	return true


## The tabs, the language rows, the map's label, the hidden canvases, the menus
## with no pad button and the buttons with no attribute, step by step.
func test_menus_attributes() -> bool:
	var t = table5()
	var tabs_seen := 0
	var tab_steps := 0
	var lang_seen := 0
	var lang_rows := 0
	var maps := 0
	var portraits := 0
	var icons := 0
	var closes := 0
	var plain := 0
	var plain_bag := 0
	var with_attrs := 0
	var recipes := 0
	for r in runs7():
		for s in r.steps:
			var lang: String = s.language
			check(s.lang == lang, "%s %s: the page's lang is the game's language" % [r.id, s.label])
			var sh := shown5(s)
			# Tabs: the six main menus, in both languages.
			var tabs: Array = sh.filter(func(e): return e.role == "tab").map(func(e): return {"role": e.role, "selected": e.selected, "tabindex": e.tabindex, "text": e.text})
			same(tabs, A11y.tabs(s.menu, t, lang), "%s %s: the menu tabs" % [r.id, s.label])
			tabs_seen += tabs.size()
			tab_steps += int(not tabs.is_empty())
			# The language buttons, the title's and the list's.
			for e in s.elements.filter(func(e): return e.language != null):
				lang_seen += 1
				check(e.pressed == A11y.language_pressed(lang)[e.language], "%s %s: the %s button's aria-pressed" % [r.id, s.label, e.language])
				if e.shown:
					check(s.menu == "language" and e.cls.begins_with("storage-row"), "%s %s: a shown language button is a row of the language list" % [r.id, s.label])
					lang_rows += 1
			# Canvases.
			for c in s.canvases:
				if c.id == "worldMap":
					maps += 1
					check(s.menu == "map" and c.shown and c.label == A11y.MAP_LABEL and c.aria_hidden == null,
						"%s %s: the map canvas, labelled %s in %s" % [r.id, s.label, c.label, lang])
				elif A11y.HIDDEN_CANVAS_IDS.has(c.id):
					check(c.aria_hidden == "true" and c.label == null, "%s %s: %s has aria-hidden" % [r.id, s.label, c.id])
					if c.id == "npcPortrait" and c.shown:
						portraits += 1
						check(s.menu == "npc", "%s %s: the NPC portrait shows in the NPC menu" % [r.id, s.label])
				elif c.cls != null and c.cls.contains("item-icon"):
					icons += 1
					check(c.aria_hidden == "true" and c.label == null, "%s %s: an item icon has aria-hidden" % [r.id, s.label])
				else:
					check(c.id == "game", "%s %s: no other canvas (%s)" % [r.id, s.label, c.id])
			if s.menu == null:
				continue
			# Menus with no pad button: the focus is on Close.
			if A11y.NO_BUTTON_MENUS.has(s.menu):
				closes += 1
				check(s.menu_ids.is_empty() and s.focus.id == "closeModal" and s.focus.label == t.tr_text("Sulge", lang),
					"%s %s: no pad button in %s; the focus is on %s" % [r.id, s.label, s.menu, s.focus.label])
				continue
			check(not s.menu_ids.is_empty(), "%s %s: the %s menu has pad buttons" % [r.id, s.label, s.menu])
			var keyed: Array = sh.map(func(e): return key7(e)).filter(func(k): return k != null)
			var bare: Array = s.menu_ids.filter(func(id): return not keyed.has(id))
			if A11y.PLAIN_BUTTON_MENUS.has(s.menu):
				same(bare, s.menu_ids, "%s %s: no button of the %s menu carries an attribute" % [r.id, s.label, s.menu])
				plain += bare.size()
			elif s.menu == "bag":
				same(bare, A11y.PLAIN_BAG_BUTTONS, "%s %s: in the bag only the drop button carries no attribute" % [r.id, s.label])
				plain_bag += bare.size()
				with_attrs += s.menu_ids.size() - bare.size()
			else:
				same(bare, [], "%s %s: every button of the %s menu carries an attribute" % [r.id, s.label, s.menu])
				with_attrs += s.menu_ids.size()
			# Recipes in the craft and build lists.
			for e in sh.filter(func(e): return e.recipe != null):
				recipes += 1
				check(e.aria_disabled == ("false" if e.available == "true" else "true"), "%s %s: %s's aria-disabled is the opposite of data-available" % [r.id, s.label, e.recipe])
	check(tabs_seen == 84 and tab_steps == 14, "84 shown tabs in 14 steps: the six main menus and the bag again, in each language (%d, %d)" % [tabs_seen, tab_steps])
	check(lang_rows == 8, "8 shown language rows: 2 in each of 2 language list steps, in each language (%d)" % lang_rows)
	check(lang_seen > lang_rows, "%d language buttons compared, the title's hidden ones included" % lang_seen)
	check(maps == 2, "the map canvas in 2 steps, one in each language (%d)" % maps)
	check(portraits == 2, "the NPC portrait in 2 steps, one in each language (%d)" % portraits)
	check(icons > 300, "%d item icons compared, each aria-hidden" % icons)
	check(closes == 6, "6 steps in the journal, the map and the help page, with the focus on Close (%d)" % closes)
	check(plain == 186, "186 pause, new game, NPC, chest and whale buttons with no attribute (%d)" % plain)
	check(plain_bag == 4 and with_attrs > 100, "4 bag drop buttons with no attribute; %d other menu buttons with one" % with_attrs)
	check(recipes == 66, "66 recipe buttons: 17 in the craft list and 16 in the build list, in each language (%d)" % recipes)
	return true


## The pad focus scroll: every one-press menu open and d-pad move, from the box's
## scrollTop before the press and the button's box before the scroll.
func test_menus_scroll_rule() -> bool:
	var opens := 0
	var no_box := 0
	var moves := 0
	var stays := 0
	var would := 0
	var scrolled := 0
	var worst := 0.0
	for r in runs7():
		var pressed := presses7(r)
		var remembered := {}
		var prev = null
		for i in r.steps.size():
			var s: Dictionary = r.steps[i]
			var sc = s.scroll
			if prev != null and prev.menu != null and prev.menu != s.menu:
				remembered[prev.menu] = float(prev.scroll.scroll_top)
			var one: bool = pressed[i].size() == 1
			if s.menu != null and one and (prev == null or prev.menu != s.menu):
				opens += 1
				var st0: float = remembered.get(s.menu, 0.0)
				if sc.focus_box == null:
					no_box += 1
					check(A11y.NO_BUTTON_MENUS.has(s.menu) and float(sc.scroll_top) == st0, "%s %s: no pad focus and no scroll" % [r.id, s.label])
				else:
					var shift: float = float(sc.scroll_top) - st0
					var box := [float(sc.focus_box[0]) + shift, float(sc.focus_box[1]) + shift]
					var raw := A11y.menu_scroll_raw(st0, box, sc.bounds, sc.scroll_height, sc.client_height)
					check(A11y.scrolls_on_open(s.menu), "%s: openModal scrolls to the pad focus" % s.menu)
					check(A11y.menu_scroll(st0, box, sc.bounds, sc.scroll_height, sc.client_height) == int(sc.scroll_top),
						"%s %s: opening %s scrolls %s to %d (%.2f)" % [r.id, s.label, s.menu, sc.container, sc.scroll_top, raw])
					worst = maxf(worst, absf(raw - float(sc.scroll_top)))
					scrolled += int(float(sc.scroll_top) != st0)
			elif s.menu != null and one and prev.menu == s.menu and DPAD.has(pressed[i][0]):
				moves += 1
				var st0: float = float(prev.scroll.scroll_top)
				var found: bool = int(s.menu_index) != int(prev.menu_index)
				var shift: float = float(sc.scroll_top) - st0
				var box := [float(sc.focus_box[0]) + shift, float(sc.focus_box[1]) + shift]
				var got := A11y.pad_move_scroll(st0, found, box, sc.bounds, sc.scroll_height, sc.client_height)
				check(got == int(sc.scroll_top), "%s %s: the scroll goes to %d (module %d)" % [r.id, s.label, sc.scroll_top, got])
				if found:
					worst = maxf(worst, absf(A11y.menu_scroll_raw(st0, box, sc.bounds, sc.scroll_height, sc.client_height) - float(sc.scroll_top)))
					scrolled += int(float(sc.scroll_top) != st0)
				else:
					stays += 1
					would += int(A11y.menu_scroll(st0, box, sc.bounds, sc.scroll_height, sc.client_height) != int(sc.scroll_top))
			prev = s
	check(opens == 27 and no_box == 6, "27 menu opens by one press, 6 of them with no pad focus (%d, %d)" % [opens, no_box])
	check(moves == 12 and stays == 2, "12 d-pad moves, 2 that found no button that way (%d, %d)" % [moves, stays])
	check(would == 1, "one of those 2 would have scrolled had focusMenu run: up from the top row (%d)" % would)
	check(scrolled == 13, "13 presses scrolled the box: 5 opens and 8 moves (%d)" % scrolled)
	check(worst <= 0.5, "the rule before rounding is within 0.5 px of the browser's whole pixels (%.2f)" % worst)
	var short := route7_run("short_pause_en")
	var tail: Array = short.steps.slice(1, 12)
	same(tail.map(func(s): return s.scroll.scroll_top), [42, 174, 306, 454, 530, 495, 495, 290, 158, 26, 26], "the short window's scrollTop after each press")
	same(tail.map(func(s): return s.menu_index), [0, 2, 4, 6, 8, 7, 7, 5, 3, 1, 1], "the pad focus after each press")
	same(tail.map(func(s): return s.scroll.focus), ["resumeGame", "pauseHelp", "pauseJournal", "pauseZoomOut", "pauseZoomReset", "pauseZoomIn", "pauseZoomIn",
		"pauseLanguage", "pauseNew", "pauseSkills", "pauseSkills"], "the pad-focused button after each press")
	check(tail.all(func(s): return int(s.scroll.client_height) == 118 and int(s.scroll.scroll_height) == 757), "the pause menu's box is 118 px tall and its content 757 px")
	for lang in ["en", "et"]:
		var big: Dictionary = route7_step("menus_" + lang, "Menu: the pause menu")
		check(int(big.scroll.client_height) == 457 and int(big.scroll.scroll_top) == 0, "%s at 1280 x 720: the box is 457 px and opening does not scroll" % lang)
	return true


func test_menus_findings() -> bool:
	var root := ProjectSettings.globalize_path("res://").path_join("../../")
	var js := FileAccess.get_file_as_string(root.path_join("src/game.js"))
	var lines := js.split("\n")
	check(FileAccess.get_sha256(root.path_join("src/game.js")) == route7.sources.get("src/game.js"), "game.js is the file the route ran")
	if lines.size() < 600:
		check(false, "game.js has its lines")
		return true
	check(lines[161].contains("focusMenu(i,false)") and lines[161].contains("pointermove"), "game.js:162: a pointer move focuses a button without the scroll")
	check(lines[164] == "  if(!menuCache.length){$('closeModal').focus({preventScroll:true});return;}", "game.js:165: a menu with no button puts the focus on Close")
	check(lines[169] == "  if(scroll){const box=button.getBoundingClientRect(),container=button.closest('[data-menu-scroll]')||$('modalContent'),bounds=container.getBoundingClientRect();if(box.top<bounds.top+8)container.scrollTop-=bounds.top-box.top+12;else if(box.bottom>bounds.bottom-8)container.scrollTop+=box.bottom-bounds.bottom+12;}",
		"game.js:170: the scroll, 8 px inside and 12 px margin")
	check(A11y.SCROLL_INSIDE == 8.0 and A11y.SCROLL_MARGIN == 12.0, "the module's 8 and 12 px")
	check(lines[186] == "  if(best>=0)focusMenu(best);", "game.js:187: no button that way, no focusMenu")
	check(lines[337].contains("focusMenu(keep>=0?keep:firstReady>=0?firstReady:0,!['help','journal'].includes(kind))"), "game.js:338: every menu but help and the journal scrolls on opening")
	check(lines[337].contains("($('recipeList')||$('modalContent')).scrollTop=menuSelections[kind]?.scroll||0"), "game.js:338: a menu opens at the scroll it was left at")
	# The map's label.
	check(lines[590].contains("content.innerHTML=tr('") and lines[590].contains(A11y.MAP_SOURCE + "');"), "game.js:591: the map canvas and its label inside a tr() text")
	var t = table5()
	var map_text: String = lines[590].get_slice("tr('", 1).trim_suffix("');")
	check(t.tr_text(map_text, "en").contains(A11y.MAP_SOURCE), "tr() in English keeps the canvas tag and its label")
	check(t.tr_text("Maailmakaart", "en") == "Maailmakaart" and t.tr_text("Maailm", "en") == "World", "the bare label is not translated either: \"Maailm\" is, but not inside a longer word")
	check(lines[604].contains("<canvas id=\"npcPortrait\" width=\"256\" height=\"256\" aria-hidden=\"true\"></canvas>"), "game.js:605: the NPC portrait has aria-hidden")
	# The short window: a pause button is taller than the box less 16 px, so one
	# edge stays outside the box after each move onto it.
	var cut := 0
	var whole := 0
	for s in route7_run("short_pause_en").steps.slice(1, 12):
		var sc: Dictionary = s.scroll
		var h: float = float(sc.focus_box[1]) - float(sc.focus_box[0])
		var out_top: float = float(sc.bounds[0]) - float(sc.focus_box[0])
		var out_bottom: float = float(sc.focus_box[1]) - float(sc.bounds[1])
		if h > float(sc.client_height) - 2.0 * A11y.SCROLL_INSIDE:
			cut += 1
			check(maxf(out_top, out_bottom) > 3.0 and maxf(out_top, out_bottom) < 5.0, "%s: the %d px button %s is %.1f px outside the box" % [s.label, h, sc.focus, maxf(out_top, out_bottom)])
		else:
			whole += 1
			check(out_top < 0.0 and out_bottom < 0.0, "%s: the %d px button %s is inside the box" % [s.label, h, sc.focus])
	check(cut == 7 and whole == 4, "7 steps with a 110 px button partly outside the 118 px box, 4 with a zoom button inside it (%d, %d)" % [cut, whole])
	# The route's own save edit: 0.6 writes null for "not in a house".
	check(FileAccess.get_file_as_string(root.path_join("src/model.js")).contains("interior:null,"), "model.js:9: a new state has interior null")
	check(lines[72].begins_with("function leaveHouse(){const out=state.interior.outside;state.interior=null;"), "game.js:73: leaving a house sets it to null")
	check(js.count("interior=false") == 0 and js.count("interior:false") == 0, "game.js never writes false")
	check(lines[593].contains("state.interior?.outside.x??state.player.x"), "game.js:594: the map's marker reads interior?.outside.x, which throws on false and not on null")
	check(FileAccess.get_file_as_string("res://fixtures/a11y_route.cjs").contains("s.interior = false;"), "the fifth slice's route sets false")
	check(route5.runs.all(func(r): return r.steps.all(func(s): return s.menu != "map")), "the fifth slice's route never opened the map")
	var bad := route7_run("map_false_en")
	same(bad.get("page_errors", []), ["TypeError: Cannot read properties of undefined (reading 'x')"], "with interior false, one page error")
	check(bad.get("error_stacks", []).size() == 1 and bad.error_stacks[0].contains("at extraMenu (src/game.js:594:341) | at openModal (src/game.js:289:522)"),
		"it is thrown at game.js:594 while openModal draws the map")
	var lb := route7_step("map_false_en", "LB: the map")
	var after := route7_step("map_false_en", "B")
	check(lb.menu == "map" and lb.modal.open, "LB from the bag opens the map")
	same(lb.menu_ids, ["wood", "herbs", "bagDrop"], "the pad's button list still holds the bag's three buttons")
	check(after.menu == "map" and after.modal.open and after.paused, "after the error B no longer closes the map")
	var good := route7_step("menus_en", "RB: map")
	check(good.menu == "map" and good.menu_ids.is_empty() and route7_step("menus_en", "B").menu == null, "with interior null the map opens and B closes the bag after it")
	return true


# ---------- Eighth slice: the 12 tr calls and the pad's scroll ----------

const RUNS8 := ["tr_calls_en", "tr_calls_et", "stick_en", "pages_en", "remember_en"]
const PANELS8 := ["modalContent", "recipeList", "recipeDetail", "modalDetail"]
const SHOTS8 := ["g7_42_journal_right_stick.png", "g7_43_crafting_opened_again.png", "g7_44_pause_opened_again.png"]
## The static texts the game writes over once it runs, in the English boot.
const REWRITTEN8 := ["#dayLabel", "#timeLabel", "#skillSubtitle", "#startOverlay > div:nth-child(1) > div:nth-child(1) > p:nth-child(5)",
	"#startButton", "#loadStatus", "#controllerStatus", "#bagCount"]


func route8_run(id: String) -> Dictionary:
	for r in route8.get("runs", []):
		if r.id == id:
			return r
	return {}


func route8_step(id: String, label: String) -> Dictionary:
	for s in route8_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


## Each panel's highest scrollTop (scrollHeight - clientHeight) in each menu of
## a run, from the steps recorded in that menu; every step must agree.
func max_scrolls8(id: String) -> Dictionary:
	var out := {}
	for s in route8_run(id).get("steps", []):
		if s.menu == null:
			continue
		for p in PANELS8:
			var v = s.panels.get(p)
			if v == null:
				continue
			var m := maxf(0.0, float(v.scroll_height) - float(v.client_height))
			var k := "%s %s" % [s.menu, p]
			if out.has(k):
				check(out[k] == m, "%s %s: the same highest scroll in every step" % [id, k])
			out[k] = m
	return out


## The scrollTop a panel holds in a step.
static func top8(s: Dictionary, panel := "modalContent") -> int:
	return int(s.panels[panel].scroll_top)


func test_scroll_route_present() -> bool:
	check(str(route8.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route8.get("chromium"))
	same(route8.get("sources", {}), route7.get("sources", {}), "the eighth slice's runs read the six files the seventh slice's runs read")
	same(route8.get("runs", []).map(func(r): return r.id), RUNS8, "5 browser runs")
	var steps := 0
	var shots: Array = []
	for r in route8.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
		var kinds: Array = ["pad", "axes", "record"] if r.has("frames") else ["pad", "record"]
		check(r.inputs.all(func(x): return kinds.has(x[0])), r.id + ": the synthetic pad only, no keyboard and no clicks")
		same(r.viewport, [1280, 720], r.id + ": the window size")
		check(r.lang == r.id.right(2), r.id + ": the language stored before the boot")
		check(r.steps[0].label == "A: the save continues" and r.steps[0].started and r.steps[0].menu == null, r.id + ": A continues the save first")
		shots.append_array(r.shots)
	check(steps == 64, "64 recorded steps (%d)" % steps)
	same(shots, SHOTS8, "3 screenshots")
	for f in shots:
		check(FileAccess.file_exists("res://evidence/" + f), "evidence/%s is in the package" % f)
	for id in ["stick_en", "pages_en"]:
		var fr: Array = route8_run(id).frames
		var rising := true
		for i in range(1, fr.size()):
			rising = rising and float(fr[i].t) > float(fr[i - 1].t)
		check(rising, id + ": the logged frame times rise")
	check(route8_run("stick_en").frames.size() == 1115 and route8_run("pages_en").frames.size() == 813, "1115 and 813 logged frames")
	check(route8_run("tr_calls_en").has("boot") and route8_run("tr_calls_et").has("boot") and route8_run("tr_calls_et").has("after_switch"),
		"the calls read at both boots, and the static copy again after the switch to English")
	var cjs := FileAccess.get_file_as_string("res://fixtures/scroll_route.cjs")
	check(cjs.contains("const y = m.tr(x);") and cjs.contains("if (window.__logging) requestAnimationFrame(f);"),
		"the route runs the page's own tr and logs one entry per animation frame")
	return true


## The 12 tr calls the fifth slice listed with an argument that is not a fixed
## text, each run in the page through the game's own tr.
func test_tr_calls() -> bool:
	var t = table5()
	var en: Dictionary = route8_run("tr_calls_en").get("boot", {})
	var et: Dictionary = route8_run("tr_calls_et").get("boot", {})
	var after: Dictionary = route8_run("tr_calls_et").get("after_switch", {})
	same([en.language, en.lang, et.language, et.lang, after.language, after.lang], ["en", "en", "et", "et", "en", "en"],
		"the boots ran in English and in Estonian, and the pad switched the second to English")
	for lang in ["en", "et"]:
		var b: Dictionary = en if lang == "en" else et
		var wrong: Array = b.pairs.filter(func(p): return t.tr_text(p[0], lang) != p[1]).map(func(p): return p[0])
		check(wrong.is_empty(), "%s: the module's tr gives the page's result for each of the %d texts (%s)" % [lang, b.pairs.size(), wrong.slice(0, 3)])
	check(en.pairs.size() == 820 and et.pairs.size() == 544, "820 texts through tr in English, 544 in Estonian")
	check(et.pairs.all(func(p): return p[0] == p[1]), "Estonian: tr returns every text unchanged")
	same(en.calls.map(func(c): return int(c.line)), golden5.other_calls.map(func(c): return int(c.line)), "the 12 calls sit on the lines the fifth slice listed")
	same(en.calls.map(func(c): return c.sites.size() if c.has("sites") else c.items.size()), [9, 52, 2, 6, 74, 7, 49, 2, 6, 3, 2, 2],
		"items per call (notify: call sites)")
	var items: Array = []
	for c in en.calls:
		if c.has("sites"):
			for s in c.sites:
				items.append_array(s.items)
		else:
			items.append_array(c.items)
	check(items.size() == 565, "565 arguments in all (%d)" % items.size())
	var bad: Array = items.filter(func(i): return t.tr_text(i.arg, "en") != i.out)
	check(bad.is_empty(), "the module's tr gives each call's English result (%s)" % [bad.slice(0, 2)])
	var et_left: Array = items.filter(func(i): return t.judge(i.arg, i.out).et_letters)
	check(et_left.is_empty(), "no English result keeps an Estonian letter (%s)" % [et_left.slice(0, 2)])
	# notify (game.js:123): 74 call sites, every argument already through tr.
	var sites: Array = en.calls[4].sites
	var kinds := {}
	for s in sites:
		kinds[s.kind] = kinds.get(s.kind, 0) + 1
	same(kinds, {"tr_text": 56, "tr_template": 6, "template": 1, "expression": 11}, "notify: the 74 call sites by the kind of argument")
	same(sites.filter(func(s): return s.kind == "expression").map(func(s): return int(s.line)), [60, 125, 265, 265, 347, 349, 423, 451, 631, 633, 808],
		"notify: the 11 sites whose argument is an expression")
	var notified := 0
	var changed := 0
	for s in sites:
		for i in s.items:
			notified += 1
			changed += 1 if i.out != i.arg else 0
	check(notified == 425 and changed == 0, "notify: 425 arguments, and its own tr changes none, each is English already (%d, %d)" % [notified, changed])
	var js := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/game.js"))
	check(js.count("notify(") == 75 and js.contains("function notify(text){"), "game.js has the 74 notify calls and the function (%d)" % js.count("notify("))
	# The NPC roles: npcData is localizedData, so game.js:605 runs tr a second time.
	check(en.calls[8].items.all(func(i): return i.out == i.arg), "NPC roles: tr of an English role is the same role, for all 6")
	check(en.calls[1].items.filter(func(i): return i.out == i.arg).size() == 23, "static text: 23 of 52 stay the same (symbols, numbers, SIMM, English, Eesti, key names)")
	# The static copy (game.js:15 to 22) against the live page.
	var reads := {"English boot": [en, "en"], "Estonian boot": [et, "et"], "after the switch": [after, "en"]}
	for name in reads:
		var b: Dictionary = reads[name][0]
		var lang: String = reads[name][1]
		check(b.static_texts.size() == 51 and b.static_attributes.size() == 9, name + ": 51 static texts and 9 attributes")
		check(b.static_texts.all(func(x): return x.expected == t.tr_text(x.source, lang)), name + ": the module's tr of each static text is the page's")
		check(b.static_attributes.all(func(x): return x.expected == t.tr_text(x.source, lang)), name + ": the module's tr of each attribute is the page's")
		check(b.title.expected == t.tr_text(b.title.source, lang) and b.title.live == b.title.expected, name + ": the page title is tr of index.html's title")
		var off: Array = b.static_attributes.filter(func(x): return x.live != x.expected)
		check(off.size() == 1 and off[0].path == "#hearts" and off[0].live == "5 / 5 \u00b7 " + off[0].expected, name + ": 8 of 9 attributes; the HUD writes the hearts' label with the count")
	same(en.static_texts.filter(func(x): return x.live != x.expected).map(func(x): return x.path), REWRITTEN8,
		"English boot: 43 of 51 static texts show tr of the source; the game writes the other 8")
	same(et.static_texts.filter(func(x): return x.live != x.expected).map(func(x): return x.path), REWRITTEN8.filter(func(p): return p != "#timeLabel"),
		"Estonian boot: 44 of 51; the clock still read 5:00")
	same(after.static_texts.filter(func(x): return x.live != x.expected).map(func(x): return x.path), REWRITTEN8 + ["#modal > div:nth-child(5)"],
		"after the switch: 42 of 51; openModal also wrote the menu hint")
	same([en.audio.live, et.audio.live, after.audio.live], [t.tr_text("\u266b Heli v\u00e4ljas", "en"), "\u266b Heli v\u00e4ljas", t.tr_text("\u266b Heli v\u00e4ljas", "en")],
		"the sound button, off: tr of the text game.js:23 picks")
	same(route8.spec.audio.texts, ["\u266b Heli sees", "\u266b Heli v\u00e4ljas"], "game.js:23 picks one of two texts")
	return true


## The right stick in a paused menu (game.js:553), frame by frame.
func test_stick_scroll_rule() -> bool:
	var mx := max_scrolls8("stick_en")
	same({"journal": mx["journal modalContent"], "craft": mx["craft recipeDetail"], "build": mx["build recipeDetail"], "skills": mx["skills modalDetail"], "map": mx["map modalContent"]},
		{"journal": 1338, "craft": 64, "build": 88, "skills": 24, "map": 3}, "the highest scroll of the panel the stick moves, per menu")
	check(mx["craft recipeList"] == 681 and mx["build recipeList"] == 576, "the long recipe lists could scroll 681 and 576")
	var fr: Array = route8_run("stick_en").frames
	var pairs := 0
	var moved := 0
	var wrong: Array = []
	var other_rules := {"truncate": 0, "ceil": 0, "raw": 0}
	var deltas := {}
	var list_moved := false
	for i in range(1, fr.size()):
		var a: Dictionary = fr[i - 1]
		var b: Dictionary = fr[i]
		if a.menu != b.menu or b.menu == null:
			continue
		pairs += 1
		var p := A11y.stick_panel(b.menu)
		var m: float = mx.get("%s %s" % [b.menu, p], 0.0)
		var ay := float(b.ay)
		for q in PANELS8:
			if (a[q] == null) != (b[q] == null):
				wrong.append("%s %s %s appears" % [b.t, b.menu, q])
				continue
			if a[q] == null:
				continue
			var want: int = A11y.stick_scroll(float(a[q]), ay, m) if q == p else int(a[q])
			if int(b[q]) != want:
				wrong.append("%s %s %s %s to %s, not %s" % [b.t, b.menu, q, a[q], b[q], want])
		list_moved = list_moved or (a.recipeList != null and a.recipeList != b.recipeList)
		if absf(ay) > A11y.STICK_DEAD:
			moved += 1
			var raw := float(a[p]) + 12.0 * ay
			other_rules["truncate"] += 1 if int(clampf(float(int(raw)), 0.0, m)) != int(b[p]) else 0
			other_rules["ceil"] += 1 if int(clampf(ceilf(raw), 0.0, m)) != int(b[p]) else 0
			other_rules["raw"] += 1 if clampf(raw, 0.0, m) != float(b[p]) else 0
		if b.menu == "journal" and float(a[p]) + 12.0 * ay >= 0.0 and float(a[p]) + 12.0 * ay <= m:
			var k := "%.2f" % ay
			if not deltas.has(k):
				deltas[k] = []
			var d := int(b[p]) - int(a[p])
			if not deltas[k].has(d):
				deltas[k].append(d)
	check(wrong.is_empty(), "stick_scroll and stick_panel give every panel's scroll after each of the %d frame pairs (%s)" % [pairs, wrong.slice(0, 3)])
	check(pairs == 1110 and moved == 627, "1110 frame pairs in a menu, 627 with the stick past 0.25 (%d)" % moved)
	same(other_rules, {"truncate": 33, "ceil": 34, "raw": 67}, "cutting off, rounding up or keeping the fraction each miss frames that rounding to the nearest pixel fits")
	same(deltas, {"1.00": [12], "0.50": [6], "0.35": [4], "0.30": [4], "0.26": [3], "0.25": [0], "0.20": [0], "-0.35": [-4], "0.00": [0], "-1.00": [-12]},
		"journal: the scroll per frame for each stick value")
	check(not list_moved, "in crafting and building the stick moves the recipe detail, never the recipe list")
	var dts: Array = []
	for i in range(1, fr.size()):
		dts.append(float(fr[i].t) - float(fr[i - 1].t))
	check(dts.min() >= 16.0 and dts.max() <= 50.5, "frames came every %.1f to %.1f ms, so 12 px a frame was not a fixed speed" % [dts.min(), dts.max()])
	var shot := route8_step("stick_en", "journal: right stick 1 again")
	check(shot.menu == "journal" and top8(shot) > 0, "the journal shot is taken in the journal, scrolled")
	return true


## The d-pad and the left stick in a menu with no pad button (game.js:556 to
## 560): 110 px a step, again after 260 ms, then every 85 ms.
func test_page_scroll_rule() -> bool:
	var mx := max_scrolls8("pages_en")
	same([mx["help modalContent"], mx["journal modalContent"], mx["map modalContent"]], [276.0, 1338.0, 3.0], "help, journal and map could scroll 276, 1338 and 3")
	var fr: Array = route8_run("pages_en").frames
	var state := {"key": "", "repeat_at": 0.0}
	var pairs := 0
	var moves := 0
	var wrong: Array = []
	var times := {}
	for i in range(1, fr.size()):
		var a: Dictionary = fr[i - 1]
		var b: Dictionary = fr[i]
		if a.menu != b.menu:
			state = {"key": "", "repeat_at": 0.0}
			continue
		if b.menu == null:
			continue
		var dir := A11y.pad_direction(b.up, b.down, false, false, float(b.lx), float(b.ly))
		var step := A11y.repeat_step(state, dir, float(b.t))
		if not A11y.NO_BUTTON_MENUS.has(b.menu):
			continue
		pairs += 1
		var want := int(a.modalContent)
		if step and int(dir[1]) != 0:
			moves += 1
			want = A11y.page_scroll(float(a.modalContent), int(dir[1]), mx.get(b.menu + " modalContent", 0.0))
			if not times.has(b.menu):
				times[b.menu] = []
			times[b.menu].append(float(b.t))
		if int(b.modalContent) != want:
			wrong.append("%s %s %s to %s, not %s" % [b.t, b.menu, a.modalContent, b.modalContent, want])
	check(wrong.is_empty(), "pad_direction, repeat_step and page_scroll give the scroll after each of the %d frame pairs (%s)" % [pairs, wrong.slice(0, 3)])
	check(moves == 54, "54 page steps in the frames (%d)" % moves)
	var steps := {}
	for s in route8_run("pages_en").steps:
		if s.menu in ["help", "journal", "map"]:
			steps[s.label] = top8(s)
	same(steps, {"Menu, down, A: the help page": 0, "help: down": 110, "help: down again": 220, "help: down held 1000 ms": 276, "help: up": 166,
		"help: left stick up 0.6 for 600 ms": 0, "help: left stick down 0.35 for 600 ms": 0, "help: up held 3000 ms": 0,
		"View, RB: the journal": 0, "journal: down": 110, "journal: down held 600 ms": 660, "LB, LB: the map": 0, "map: down": 3, "map: up": 0},
		"the scroll after each step in help, the journal and the map")
	var hold: Array = times.get("journal", []).slice(1)
	same(hold.map(func(x): return roundi(x - float(hold[0]))), [0, 267, 367, 467, 567], "journal, down held 600 ms: steps at 0, 267, then each 100 ms (85 ms and the next frame)")
	same([A11y.pad_direction(false, false, false, false, 0.0, 0.35), A11y.pad_direction(false, false, false, false, 0.0, -0.6), A11y.pad_direction(true, false, false, false, 0.0, 0.9),
		A11y.pad_direction(false, false, false, false, 0.5, 0.5), A11y.pad_direction(false, false, false, false, -0.6, 0.5)], [[], [0, -1], [0, -1], [0, 1], [-1, 0]],
		"the left stick moves past 0.40, the d-pad first, the vertical axis on a tie")
	return true


## A menu opened again (game.js:132, :284 and :338): the saved data-key and scroll.
func test_remembered_scroll() -> bool:
	var rid := "remember_en"
	var craft := route8_step(rid, "crafting: down 8 times")
	var again := route8_step(rid, "RB, RB: crafting again")
	check(craft.scroll.focus == "peacePotion" and int(craft.menu_index) == 16 and top8(craft, "recipeList") == 681, "crafting left at peacePotion with the list at 681")
	var ready: Array = again.elements.filter(func(e): return e.get("recipe") != null).map(func(e): return e.available == "true")
	check(ready.size() == again.menu_ids.size(), "one ready flag per recipe button")
	check(A11y.reopen_index("peacePotion", again.menu_ids, ready) == 16 and int(again.menu_index) == 16 and again.scroll.focus == "peacePotion" and top8(again, "recipeList") == 681,
		"crafting opened again from the bag focuses peacePotion at 681")
	check(A11y.reopen_index("", again.menu_ids, ready) == 0 and again.menu_ids[0] == "fiber" and ready[0], "with no saved key it would be fiber, the first ready recipe")
	var build := route8_step(rid, "RB: building")
	var build_ready: Array = build.elements.filter(func(e): return e.get("recipe") != null).map(func(e): return e.available == "true")
	check(A11y.reopen_index("", build.menu_ids, build_ready) == int(build.menu_index) and build.scroll.focus == "table", "building's first open focuses its first ready plan, table")
	var left := route8_step(rid, "building: down 6 times")
	check(left.scroll.focus == "goldLamp" and top8(left, "recipeList") == 576, "building left at goldLamp with the list at 576")
	var lb := route8_step(rid, "LB: crafting from building")
	var rb := route8_step(rid, "RB: building from crafting")
	check(lb.scroll.focus == "peacePotion" and top8(lb, "recipeList") == 681 and rb.scroll.focus == "goldLamp" and top8(rb, "recipeList") == 576,
		"LB and RB between the two keep both lists where they were left")
	var first := route8_step(rid, "Menu: the pause menu")
	var down := route8_step(rid, "pause: down 4 times")
	var back := route8_step(rid, "Menu: the pause menu again")
	check(top8(first) == 0 and first.scroll.focus == "resumeGame", "a fresh pause menu opens at 0 on resumeGame")
	check(down.scroll.focus == "pauseZoomReset" and int(down.menu_index) == 8 and top8(down) == 192, "pause left at pauseZoomReset with the menu at 192")
	var keys: Array = back.menu_ids.map(func(_x): return "")
	check(A11y.UNKEYED_MENUS.has("pause") and A11y.reopen_index("", keys, keys.map(func(_x): return false)) == 0 and int(back.menu_index) == 0 and back.scroll.focus == "resumeGame",
		"pause opened again focuses resumeGame, not pauseZoomReset: its buttons have no data-key")
	var f0: Array = first.scroll.focus_box
	var before := [float(f0[0]) - 192.0, float(f0[1]) - 192.0]
	check(A11y.menu_scroll(192.0, before, back.scroll.bounds, float(back.scroll.scroll_height), float(back.scroll.client_height)) == 26 and top8(back) == 26,
		"menu_scroll from the saved 192 brings resumeGame into view at 26")
	same(back.scroll.focus_box, [float(f0[0]) - 26.0, float(f0[1]) - 26.0], "resumeGame's box is the first open's box moved up by 26")
	var js := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/game.js")).split("\n")
	var save := "menuSelections[menuKind]={key:menuCache[menuIndex]?.dataset.key,scroll:($('recipeList')||$('modalContent')).scrollTop}"
	check(js[131].begins_with("function closeModal(){if(menuKind)" + save), "game.js:132: closeModal saves the key and the scroll")
	check(js[283].contains("if(menuKind)" + save + ";const previousKey=menuSelections[kind]?.key;"), "game.js:284: openModal saves the menu it leaves")
	check(js[285].contains("menuDirection=null;menuRepeatAt=0;"), "game.js:286: openModal resets the held direction")
	check(js[289].contains("kind==='pause'") and js[289].contains("<button id=\"resumeGame\"") and not js[289].contains("data-key"), "game.js:290: the pause buttons have ids and no data-key")
	check(js[337].contains("($('recipeList')||$('modalContent')).scrollTop=menuSelections[kind]?.scroll||0;const keep=previousKey?menuCache.findIndex(b=>b.dataset.key===previousKey):-1;const firstReady=menuCache.findIndex(b=>b.dataset.available==='true');focusMenu(keep>=0?keep:firstReady>=0?firstReady:0,!['help','journal'].includes(kind));"),
		"game.js:338: the saved scroll, then the saved key, the first ready button or the first")
	check(js[220] == "const workbenchKinds=['craft','build','fire','furnace'];" and A11y.WORKBENCH_KINDS == ["craft", "build", "fire", "furnace"], "game.js:221: the four workbench menus")
	check(js[552].contains("if(Math.abs(ay)>.25){const panel=menuKind==='skills'?$('modalDetail'):workbenchKinds.includes(menuKind)?$('recipeDetail'):$('modalContent');panel.scrollTop+=ay*12;}"),
		"game.js:553: the right stick moves one panel 12 px a pad read")
	check(js[555].contains("else if(Math.max(Math.abs(lx),Math.abs(ly))>.40)direction=Math.abs(ly)>=Math.abs(lx)?{x:0,y:Math.sign(ly)}:{x:Math.sign(lx),y:0};"), "game.js:556: the left stick past 0.40")
	check(js[557].contains("if(!menuCache.length&&direction.y)$('modalContent').scrollTop+=direction.y*110;else moveMenu(direction.x,direction.y);menuRepeatAt=now+260;}"), "game.js:558: a new direction, then 260 ms")
	check(js[558].contains("if(!menuCache.length&&direction.y)$('modalContent').scrollTop+=direction.y*110;else moveMenu(direction.x,direction.y);menuRepeatAt=now+85;}"), "game.js:559: then every 85 ms")
	check(js[881].begins_with("function frame(time){") and js[881].contains("const pad=readPad();") and js[881].count("readPad(") == 1, "game.js:882: one pad read per animation frame")
	return true


# ---------- Ninth slice: the chest's moves, regrowth and the speed potion ----------

## fixtures/play_route.json: browser 0.6 by a synthetic pad (fixtures/play_route.cjs).
const RUNS9 := ["chest_en", "chest_full_en", "regrow_en", "speed_en", "speed_boat_en"]
const SHOTS9 := ["g7_45_chest_full_bag.png", "g7_46_speed_potion_used.png"]
## Why each regrowth pick is not back after the sleep, or "alive" when it is.
const REASONS9 := {268: "alive", 260: "alive", 182: "alive", 101: "time", 52561: "alive", 113331: "alive", 8002: "time", 105: "time",
	10398: "time", 148: "time", 215: "type", 60082: "type", 600: "cave", 52: "npc", 188: "alive", 10784: "alive", 94: "building", 49435: "alive"}


func route9_run(id: String) -> Dictionary:
	for r in route9.get("runs", []):
		if r.id == id:
			return r
	return {}


func route9_step(id: String, label: String) -> Dictionary:
	for s in route9_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


## save_pad_a's state, the save every run starts from before its edits.
func save9() -> Dictionary:
	for c in golden.get("title_cases", []):
		if c.id == "save_pad_a":
			return JSON.parse_string(c.raw).state
	return {}


## The item ids: newGame (model.js:9) gives the bag one key for each name.
func names9() -> Array:
	return save9().get("inventory", {}).keys()


func full_bag9(nonzero: Dictionary) -> Dictionary:
	var inv := {}
	for k in names9():
		inv[k] = 0
	for k in nonzero:
		inv[k] = int(nonzero[k])
	return inv


static func nonzero9(inv: Dictionary) -> Dictionary:
	var out := {}
	for k in inv:
		if int(inv[k]) != 0:
			out[k] = inv[k]
	return out


## The pad buttons pressed before each record, from the run's input log.
static func segments9(r: Dictionary) -> Array:
	var segs: Array = []
	var cur: Array = []
	for x in r.inputs:
		if x[0] == "record":
			segs.append(cur)
			cur = []
		elif x[0] == "pad":
			for b in x[1]:
				if not cur.has(int(b)):
					cur.append(int(b))
	return segs


func resources9(picks: Array) -> Array:
	return picks.map(func(p): return {"id": p.id, "x": float(p.x), "y": float(p.y), "type": p.type, "alive": p.alive, "removed": p.removed, "hp": p.hp, "in_cave": p.in_cave})


static func pick_state9(res: Array, times: Dictionary) -> Array:
	return res.map(func(x): return {"id": x.id, "alive": x.alive, "removed": x.removed, "hp": x.hp, "regrowth": times.get(str(int(x.id)), null)})


static func read_state9(picks: Array) -> Array:
	return picks.map(func(p): return {"id": p.id, "alive": p.alive, "removed": p.removed, "hp": p.hp, "regrowth": p.regrowth})


func test_play_route_present() -> bool:
	check(str(route9.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route9.get("chromium"))
	same(route9.get("sources", {}), route8.get("sources", {}), "the ninth slice's runs read the six files the eighth slice's runs read")
	same(route9.get("runs", []).map(func(r): return r.id), RUNS9, "5 browser runs")
	var steps := 0
	var shots: Array = []
	for r in route9.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
		check(r.inputs.all(func(x): return ["pad", "axes", "record"].has(x[0])), r.id + ": the synthetic pad only, no keyboard and no clicks")
		same(r.viewport, [1280, 720], r.id + ": the window size")
		check(r.lang == "en", r.id + ": English stored before the boot")
		check(r.steps[0].label == "A: the save continues" and r.steps[0].started and r.steps[0].menu == null, r.id + ": A continues the save first")
		check(r.steps.all(func(s): return s.game.toast.writes != null), r.id + ": each record counts the toast's writes")
		for k in r:
			if str(k).begins_with("frames"):
				var fr: Array = r[k]
				var rising := fr.size() > 50
				for i in range(1, fr.size()):
					rising = rising and float(fr[i].t) > float(fr[i - 1].t)
				check(rising, "%s %s: %d logged frames, their times rise" % [r.id, k, fr.size()])
		shots.append_array(r.shots)
	check(steps == 58, "58 recorded steps (%d)" % steps)
	same(shots, SHOTS9, "2 screenshots")
	for f in shots:
		check(FileAccess.file_exists("res://evidence/" + f), "evidence/%s is in the package" % f)
	var cjs := FileAccess.get_file_as_string("res://fixtures/play_route.cjs")
	check(cjs.contains("new MutationObserver(") and cjs.contains("if (window.__logging) requestAnimationFrame(f);") and cjs.contains("get resources(){return resources}"),
		"the route counts toast writes, logs frames and reads the resources")
	return true


func test_chest_moves() -> bool:
	var names := names9()
	check(names.size() == 37 and names.has("cloth") and names.has("fiber") and names.has("water"), "%d item ids from save_pad_a's bag" % names.size())
	var english: String = table5().translate(Play.BAG_FULL_TOAST)
	check(english == "Backpack full. Make room or use a storage chest.", "the bag-full toast in English (%s)" % english)
	var moves := 0
	var fails := 0
	var dpad := 0
	var labels := 0
	for id in ["chest_en", "chest_full_en"]:
		var r := route9_run(id)
		var segs := segments9(r)
		var opened: Dictionary = r.steps[1]
		check(opened.label == "A: the chest menu" and opened.game.menu == "chest" and segs[1] == [0], id + ": A opens the chest menu")
		var inv := full_bag9(r.steps[0].game.inventory)
		var chest: Dictionary = opened.game.chest.duplicate()
		same(opened.menu_ids, Play.chest_keys(inv, chest), id + ": the menu's keys on opening")
		check(opened.game.focus_key == Play.chest_keys(inv, chest)[0], id + ": the first button has the focus on opening")
		for i in range(2, r.steps.size()):
			var prev: Dictionary = r.steps[i - 1].game
			var s: Dictionary = r.steps[i]
			var g: Dictionary = s.game
			var b: Array = segs[i]
			var w0 := int(prev.toast.writes)
			var what := "%s step %d (%s)" % [id, i, s.label]
			if b == [0] or b == [2]:
				var act := Play.press("a" if b == [0] else "x", str(prev.focus_key))
				var m := Play.move(inv, chest, act.id, act.to_chest, act.stack, int(g.bag_slots), names)
				moves += 1
				same(nonzero9(m.inventory), g.inventory, what + ": the bag")
				same(m.chest, g.chest, what + ": the chest")
				check(Play.used_slots(m.inventory) == int(g.used_slots), what + ": the used slots")
				if m.ok:
					var keys := Play.chest_keys(m.inventory, m.chest)
					check(int(g.toast.writes) == w0, what + ": no toast")
					same(s.menu_ids, keys, what + ": the menu opened again with these keys")
					check(g.focus_key == Play.focus_after(str(prev.focus_key), keys), what + ": the focus after the move (%s)" % g.focus_key)
				else:
					fails += 1
					check(int(g.toast.writes) == w0 + 1 and g.toast.text == english, what + ": one bag-full toast")
					same(s.menu_ids, r.steps[i - 1].menu_ids, what + ": the menu is not opened again")
					check(g.focus_key == prev.focus_key, what + ": the focus stays")
				inv = m.inventory
				chest = m.chest
			elif b.size() == 1 and [12, 13, 14, 15].has(b[0]):
				dpad += 1
				same(g.inventory, prev.inventory, what + ": the d-pad moves no item")
				same(g.chest, prev.chest, what + ": the d-pad moves no item from the chest")
				check(int(g.toast.writes) == w0 and s.menu_ids.has(g.focus_key) and g.focus_key != prev.focus_key, what + ": the d-pad moves the focus")
			elif b == [1]:
				check(g.menu == null and not g.paused, what + ": B closes the menu")
			else:
				check(false, what + ": an input this test does not know")
			if g.menu == "chest":
				for st in g.stacks:
					var k := Play.key_parts(st[0])
					var n := int((inv if k.to_chest else chest).get(k.id, 0))
					check(st[1] == "Move stack (%d)" % Play.stack_label_count(n), "%s: %s says %s for %d" % [what, st[0], st[1], n])
					labels += 1
				for row in g.rows:
					var k := Play.key_parts(row[0])
					var n := int((inv if k.to_chest else chest).get(k.id, 0))
					check(str(row[1]).contains(" \u00b7 %d " % n), "%s: %s shows %d" % [what, row[0], n])
	check(moves == 14 and fails == 3 and dpad == 12, "14 moves by A and X, 3 of them refused, 12 d-pad steps (%d, %d, %d)" % [moves, fails, dpad])
	check(labels == 115, "115 stack labels read (%d)" % labels)
	# Direct cases of the same rules.
	var bag := full_bag9({"fiber": 380, "cloth": 15})
	check(Play.used_slots(bag) == 20 and Play.stack_amount(bag, {"cloth": 30}, "cloth", false, 20) == 5 and Play.stack_amount(bag, {"cloth": 30}, "cloth", true, 20) == 15,
		"a full bag with 15 cloth takes 5 more; a deposit takes up to 20 of the bag's")
	check(Play.stack_amount(bag, {"water": 3}, "water", false, 20) == 0 and not Play.can_add(bag, 20, "water", 1) and Play.can_add(bag, 25, "water", 1),
		"no new item fits a full bag; 25 slots (one bag upgrade) take it")
	check(not Play.transfer(bag, {}, "nothing", true, 1, 20, names).ok and not Play.transfer(bag, {"cloth": 3}, "cloth", false, 0, 20, names).ok, "an unknown id or an amount under 1 moves nothing")
	check(not Play.transfer(bag, {}, "cloth", true, 16, 20, names).ok and Play.transfer(bag, {}, "cloth", true, 15, 20, names).ok,
		"a deposit needs the count in the bag: 16 of 15 cloth moves nothing, 15 moves (model.js:134); the menu never asks for more")
	same(Play.press("x", "out:cloth"), Play.press("x", "out:cloth:stack"), "X does the same on a row and on its stack button")
	check(not Play.press("a", "out:cloth").stack and Play.press("a", "out:cloth:stack").stack, "A moves one on a row and a stack on the stack button")
	return true


func test_regrowth_rule() -> bool:
	var r := route9_run("regrow_en")
	var st := save9()
	var home: Dictionary = st.home
	var npcs: Array = r.npcs
	var buildings: Array = st.buildings + r.pick_buildings
	check(int(home.level) == 0 and home.order == null and st.buildings.is_empty(), "save_pad_a has no house and no buildings")
	same(npcs.map(func(n): return n.id), ["ranger", "miner", "trader", "karjon", "anyo", "diego"], "the six NPCs and their places")
	var res := resources9(r.picks_loaded)
	var times := {}
	for p in r.picks:
		if p.regrowth_from_save != null:
			times[str(int(p.id))] = float(p.regrowth_from_save)
	check(r.picks_loaded.all(func(p): return not p.alive) and times.size() == 14, "the 18 picks load dead, 14 with a time from the save")
	same(r.picks_loaded.map(func(p): return p.regrowth), r.picks.map(func(p): return p.regrowth_from_save), "the loaded times are the save's")
	check(r.picks_loaded.filter(func(p): return p.removed).map(func(p): return int(p.id)) == [260, 52], "wood 260 and 52 load as removed stumps")
	var fr: Array = r.frames
	var tick := float(fr[0].tick)
	var bad_tick := 0
	var bad_state := 0
	var check_ages: Array = []
	for k in range(1, fr.size()):
		var t := Play.world_tick(tick, float(fr[k].age) - float(fr[k - 1].age))
		if absf(float(t.tick) - float(fr[k].tick)) > 1e-6:
			bad_tick += 1
		tick = float(fr[k].tick)
		if t.check:
			var out := Play.regrow(res, times, float(fr[k - 1].age), home, npcs, buildings)
			res = out.resources
			times = out.regrowth
			check_ages.append(float(fr[k - 1].age))
		if diff(res.map(func(x): return 1 if x.alive else 0), fr[k].alive) != "" or diff(res.map(func(x): return times.get(str(int(x.id)), null)), fr[k].regrowth) != "":
			bad_state += 1
	check(bad_tick == 0 and bad_state == 0, "%d frames: world_tick gives each frame's worldTick and regrow each frame's picks (%d, %d off)" % [fr.size(), bad_tick, bad_state])
	check(check_ages.size() == 8, "8 checks in the 8 logged seconds (%d)" % check_ages.size())
	var gaps: Array = []
	for i in range(1, check_ages.size()):
		gaps.append(float(check_ages[i]) - float(check_ages[i - 1]))
	check(gaps.all(func(x): return x >= 1.0 - 1e-6 and x < 1.02), "the checks come 1 s apart plus the part of a frame over 1 s (%s)" % str(gaps))
	var first := float(check_ages[0])
	for p in [[8002, 360.0], [105, 1080.0], [10398, 720.0], [148, 360.0]]:
		check(float(times[str(p[0])]) == first + p[1] and float(times[str(p[0])]) == Play.first_due(res.filter(func(x): return int(x.id) == p[0])[0].type, first),
			"pick %d with no time gets the first check's world age + %d" % [p[0], p[1]])
	same(pick_state9(res, times), read_state9(r.picks_world), "the picks read after the 8 seconds")
	# The sleep.
	var before: Dictionary = route9_step("regrow_en", "8 seconds standing").game
	var after: Dictionary = route9_step("regrow_en", "A: rest until morning").game
	var slept := Play.sleep(float(before.world_age), float(before.time), int(before.day))
	var sleep_age := float(after.world_age) - float(after.time)
	check(absf(sleep_age - float(slept.world_age)) < 1e-6 and int(after.day) == int(slept.day) and float(slept.time) == 0.0,
		"resting adds 360 minus the time of day (%.3f), day %d" % [float(slept.world_age) - float(before.world_age), int(after.day)])
	check(int(after.toast.writes) == int(before.toast.writes) + 1 and after.toast.text == table5().translate("HEA HOMMIK!"), "one morning toast (%s)" % after.toast.text)
	var o := Play.regrow(res, times, sleep_age, home, npcs, buildings)
	same(pick_state9(o.resources, o.regrowth), read_state9(r.picks_sleep), "the picks after the sleep")
	same(read_state9(r.picks_after), read_state9(r.picks_sleep), "1.5 seconds later nothing more came back")
	var reasons := {}
	for x in o.resources:
		var due: float = float(o.regrowth.get(str(int(x.id)), -1.0))
		reasons[int(x.id)] = Play.regrow_block(x, due, sleep_age, home, npcs, buildings)
	same(reasons, REASONS9, "why each pick is or is not back after the sleep")
	check(o.resources.filter(func(x): return x.alive).all(func(x): return x.hp == 3 and not x.removed), "a pick that comes back has 3 hp and is not a removed stump")
	# The measures behind the npc and building reasons.
	var at := func(id: int) -> Dictionary: return res.filter(func(x): return int(x.id) == id)[0]
	var anyo: Dictionary = npcs.filter(func(n): return n.id == "anyo")[0]
	var dist := func(id: int) -> float: return Vector2(float(anyo.x) - at.call(id).x, float(anyo.y) - at.call(id).y).length()
	check(dist.call(52) < 56.0 and dist.call(52) > 50.0 and dist.call(188) > 56.0 and dist.call(10784) > 18.0 and dist.call(10784) < 23.0,
		"Anyo: wood 52 at %.1f px (under 56), wood 188 at %.1f px, pebble 10784 at %.1f px (over 18)" % [dist.call(52), dist.call(188), dist.call(10784)])
	var c94 := Vector2((17 + 0.5) * 32, (38 + 0.5) * 32) - Vector2(at.call(94).x, at.call(94).y)
	var c49 := Vector2((26 + 0.5) * 32, (49 + 0.5) * 32) - Vector2(at.call(49435).x, at.call(49435).y)
	check(absf(c94.x) < 30 and absf(c94.y) < 30 and c94.length() > 30 and absf(c49.x) >= 30 and absf(c49.y) < 30,
		"herb 94 is in the chest's 60 x 60 box at %.1f px from its centre; herb 49435 is %.1f px off on x" % [c94.length(), absf(c49.x)])
	# Direct cases the browser run does not drive: the yard, the prefab house and the death times.
	var dead := {"id": 1, "x": 800.0, "y": 1000.0, "type": "herbs", "alive": false, "in_cave": false}
	check(Play.regrow_block(dead, 0.0, 10.0, {"level": 1, "x": 24, "y": 33, "order": null}, [], []) == "yard" and Play.prefab_blocked({"level": 1, "x": 24, "y": 33}, 800.0, 1000.0),
		"a dead herb at (800, 1000) by a level 1 home is in the yard (and the prefab box)")
	check(Play.regrow_block(dead, 0.0, 10.0, {"level": 0, "x": 24, "y": 33, "order": {"day": 9}}, [], []) == "yard" and not Play.prefab_blocked({"level": 0, "x": 24, "y": 33}, 800.0, 1000.0),
		"an ordered house makes the yard before it is built; the prefab box needs level 1")
	var near := dead.duplicate()
	near.x = 700.0
	check(Play.regrow_block(near, 0.0, 10.0, {"level": 1, "x": 24, "y": 33, "order": null}, [], []) == "yard" and not Play.prefab_blocked({"level": 1, "x": 24, "y": 33}, 700.0, 1000.0),
		"x 700 is in the yard and not in the prefab box")
	check(Play.death_due("chop", "wood", 10.0) == 1090.0 and Play.death_due("chop", "stone", 10.0) == 370.0 and Play.death_due("gather", "pebble", 10.0) == 730.0
		and Play.death_due("gather", "branch", 10.0) == 370.0 and Play.death_due("build", "herbs", 10.0) == 370.0, "the times a resource gets when it dies (game.js:352, :453, model.js:198)")
	return true


func test_speed_potion_rule() -> bool:
	var speeds := {}
	var bad := 0
	var ends: Array = []
	for pair in [["speed_en", "frames_before"], ["speed_en", "frames_during"], ["speed_en", "frames_end"], ["speed_boat_en", "frames_before"], ["speed_boat_en", "frames_during"]]:
		var fr: Array = route9_run(pair[0])[pair[1]]
		for k in range(1, fr.size()):
			var a: Dictionary = fr[k - 1]
			var b: Dictionary = fr[k]
			var dt := float(b.age) - float(a.age)
			var eff := {} if a.speed == null else {"speed": float(a.speed)}
			var f := Play.frame(eff, dt, b.boat != null, b.paused)
			var left = f.effects.get("speed", null)
			if dt <= 0 or (left == null) != (b.speed == null) or (left != null and absf(float(left) - float(b.speed)) > 1e-6):
				bad += 1
			var lx := float(b.lx)
			var want := lx * float(f.speed) * dt if absf(lx) > 0.18 else 0.0
			if absf((float(b.x) - float(a.x)) - want) > 1e-6 or float(b.y) != float(a.y):
				bad += 1
			if absf(lx) > 0.18:
				var key := "%s %.1f" % [pair[0], f.speed]
				speeds[key] = int(speeds.get(key, 0)) + 1
			if a.speed != null and float(a.speed) > 0 and float(b.speed) == 0:
				ends.append([float(a.age), float(b.age), (float(b.x) - float(a.x)) / dt])
	check(bad == 0, "every logged frame: the effect counts down by the frame's time and Simm moves stick x speed x time (%d off)" % bad)
	same(speeds, {"speed_en 105.0": 243, "speed_en 157.5": 178, "speed_boat_en 85.0": 59, "speed_boat_en 127.5": 59}, "moving frames by speed: 105 and 157.5 on foot, 85 and 127.5 in the boat")
	var steps: Array = route9_run("speed_en").steps
	var labels: Array = steps.map(func(s): return s.label)
	var i1 := labels.find("A on use: the first potion")
	var i2 := labels.find("A on use: the second potion")
	var p0: Dictionary = steps[i1 - 1].game
	var p1: Dictionary = steps[i1].game
	var p2: Dictionary = steps[i1 + 1].game
	check(int(p0.inventory.speedPotion) == 2 and int(p1.inventory.speedPotion) == 1 and p0.paused and p1.paused, "the first potion is drunk in the paused bag")
	same(Play.drink(p0.effects, "speedPotion", 2), p1.effects, "drink gives 90 seconds")
	check(steps[i1 + 1].label == "1000 ms in the bag" and float(p2.effects.speed) == 90.0 and float(p2.world_age) == float(p1.world_age) and float(p1.world_age) == float(p0.world_age),
		"1000 ms in the bag: the world age and the 90 seconds stand still")
	var q0: Dictionary = steps[i2 - 1].game
	var q1: Dictionary = steps[i2].game
	check(float(q0.effects.speed) > 86.0 and float(q0.effects.speed) < 88.0 and float(q1.effects.speed) == 90.0 and not q1.inventory.has("speedPotion"),
		"the second potion during the effect sets %.2f back to 90, not %.2f, and uses the last potion" % [float(q0.effects.speed), float(q0.effects.speed) + 90.0])
	same(Play.drink(q0.effects, "speedPotion", 1), q1.effects, "drink sets 90 whatever is left")
	check(p1.focus_key == "use:speedPotion" and q1.focus_key == "wood", "after a potion the focus stays on Use; after the last one it goes to the first bag slot")
	check(p1.bag_feedback == table5().translate("Kasutasid") + " Speed potion", "the bag's note: %s" % p1.bag_feedback)
	var drunk := float(q1.world_age)
	check(ends.size() == 1 and float(ends[0][0]) < drunk + 90.0 and float(ends[0][1]) >= drunk + 90.0 - 1e-9 and absf(float(ends[0][2]) - 105.0) < 1e-6,
		"the effect ends on the frame where 90 world seconds have passed since the last potion, and that frame moves at 105 (%s)" % str(ends))
	var boat: Array = route9_run("speed_boat_en").steps
	var bl: Array = boat.map(func(s): return s.label)
	var b1: Dictionary = boat[bl.find("A on use: the potion")].game
	check(b1.boat == "boat-route" and float(b1.effects.speed) == 90.0, "the potion in the boat")
	check(Play.drink({}, "healPotion", 3) == null and Play.drink({}, "speedPotion", 0) == null, "drink: no effect for a heal potion; nothing with none in the bag")
	same(Play.drink({"speed": 4.0}, "peacePotion", 1), {"speed": 4.0, "peace": 120.0}, "a peace potion gives 120 seconds and keeps the speed")
	same(Play.frame({"speed": 30.0}, 0.5, false, true), {"effects": {"speed": 30.0}, "speed": 0.0}, "a paused frame counts nothing down")
	return true


func test_play_findings() -> bool:
	var js := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/game.js")).split("\n")
	var md := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/model.js")).split("\n")
	check(md[2] == "export const STACK_SIZE = 20;" and Play.STACK_SIZE == 20, "model.js:3: stacks of 20")
	check(md[82] == "export function usedSlots(s){return Object.values(s.inventory).reduce((n,v)=>n+Math.ceil(v/STACK_SIZE),0);}", "model.js:83: usedSlots")
	check(md[83].begins_with("export function addItem(s,id,amount){if(!Object.hasOwn(s.inventory,id)||!Number.isInteger(amount)||amount<0)return false;") and md[83].contains("if(usedSlots(s)>(s.bagSlots||20))"), "model.js:84: addItem")
	check(md[132] == " if(!names[id]||!Number.isInteger(amount)||amount<1)return false;chest.items??={};" and md[133] == " if(toChest){if((s.inventory[id]||0)<amount)return false;s.inventory[id]-=amount;chest.items[id]=(chest.items[id]||0)+amount;}"
		and md[134] == " else{if((chest.items[id]||0)<amount||!addItem(s,id,amount))return false;chest.items[id]-=amount;}return true;", "model.js:133 to :135: transferItem")
	check(md[148].contains("else if(id==='speedPotion')s.effects.speed=90;else if(id==='peacePotion')s.effects.peace=120;"), "model.js:149: 90 and 120 seconds, set, not added")
	check(md[150].begins_with("export function tickEffects(s,dt){for(const k of Object.keys(s.effects))s.effects[k]=Math.max(0,s.effects[k]-dt);"), "model.js:151: tickEffects")
	check(md[151].contains("if(r.inCave||r.alive||!['wood','herbs','berries','cactus',...Object.keys(forageDefs)].includes(r.type))continue;"), "model.js:152: the cave, alive and type skips")
	check(md[152] == " const due=s.regrowth[r.id]??(s.regrowth[r.id]=s.worldAge+(r.type==='wood'?1080:r.type==='pebble'?720:360));", "model.js:153: the first time")
	check(md[154].contains("(r.type==='wood'?56:18)") and md[154].contains("Math.abs((b.x+.5)*32-r.x)<30&&Math.abs((b.y+.5)*32-r.y)<30"), "model.js:155: the NPC gap and the building box")
	check(md[155] == " r.alive=true;r.removed=false;r.hp=3;delete s.regrowth[r.id];}}", "model.js:156: back with 3 hp")
	check(md[184].contains("branch:{item:'wood',quantity:1,label:'Korja oks',delay:360}") and md[184].contains("delay:720},sand:{item:'sand',quantity:3,label:'Korja liiva',delay:360}")
		and Play.FORAGE_DELAY == {"branch": 360, "pebble": 720, "sand": 360}, "model.js:185: the three loose kinds and their delays")
	check(md[197].contains("s.regrowth[r.id]=s.worldAge+def.delay;"), "model.js:198: gatherLoose sets the delay")
	check(md[262] == "export function prefabBlocked(s,x,y){const h=homeState(s);return h.level>0&&x>(h.x-2)*32&&x<(h.x+3)*32&&y>(h.y-3)*32&&y<(h.y+.4)*32;}", "model.js:263: prefabBlocked")
	check(js[351].contains("if(r.hp<=0){r.alive=false;state.regrowth[r.id]=state.worldAge+(r.type==='wood'?1080:360);"), "game.js:352: a chop or a pick sets 1080 or 360")
	check(js[452].contains("resource.alive=false;state.regrowth[resource.id]=state.worldAge+360;"), "game.js:453: a building on a loose resource sets 360")
	check(js[491].begins_with("  elapsed+=dt;tickEffects(state,dt);") and js[497].contains("const speed=(state.boatId?85:105)*(state.effects.speed>0?1.5:1)"), "game.js:492 and :498: the effects count down before the speed is read")
	check(js[505].begins_with("  worldTick+=dt;if(worldTick>=1){worldTick=0;") and js[505].ends_with("regrowResources(state,resources);respawnWildlife();}") and js[507].contains("advanceTime(state,dt);"),
		"game.js:506 and :508: the check each world second, before advanceTime")
	check(js[561].contains("if(menuKind==='chest'&&pressed(2))transferFocusedStack();"), "game.js:562: X in the chest menu")
	check(js[577].begins_with("function moveChestStack(id,toChest){const source=toChest?state.inventory:chestOpen.items;let amount=Math.min(STACK_SIZE,source[id]||0);if(!toChest)while(amount>0&&!addItem({...state,inventory:{...state.inventory}},id,amount))amount--;")
		and js[577].ends_with("else notify(tr('Seljakott on t\u00e4is. Tee ruumi v\u00f5i kasuta hoiukasti.'));}"), "game.js:578: moveChestStack")
	check(js[578] == "function transferFocusedStack(){const key=menuCache[menuIndex]?.dataset.key;if(!key)return;const[direction,id]=key.split(':');moveChestStack(id,direction==='in');}", "game.js:579: X splits the key")
	check(js[596].contains("A liigutab \u00fche eseme. X liigutab kuni 20 eset."), "game.js:597: the menu's note names A and X")
	check(js[597].contains("if(!n)continue;") and js[597].contains("stack.textContent=tr`Liiguta pakk (${Math.min(STACK_SIZE,n)})`;"), "game.js:598: rows above 0 only; the label is min(20, n)")
	check(js[627] == " else if(t.kind==='chest'){chestOpen=t.ref;chestOpen.items??={};openModal('chest');}", "game.js:628: A on a chest")
	check(js[807].begins_with("function sleepUntilMorning(){state.worldAge+=360-state.time;state.day++;state.time=0;") and js[807].contains("regrowResources(state,resources);"), "game.js:808: the sleep")
	check(js[881].contains("const dt=last?Math.min((time-last)/1000,.05):0;") and js[881].contains("if(!paused&&started&&assetsReady){update(dt,pad);draw();}"), "game.js:882: update runs only when not paused")
	check(js[62].contains("openModal('bag');const use=$('bagUse');if(use&&!use.disabled)focusMenu(menuCache.indexOf(use));"), "game.js:63: Use keeps the focus while it is there")
	var hint: String = table5().translate("Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi")
	check(js[337].contains("tr('Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi')"), "game.js:338: the hint for the other menus")
	# Finding: a stack move into a full bag moves what fits the open stack.
	var fit: Dictionary = route9_step("chest_full_en", "X on out:cloth: as much as fits").game
	check(int(fit.inventory.cloth) == 20 and int(fit.chest.cloth) == 25 and int(fit.used_slots) == 20 and int(fit.toast.writes) == 1, "a full bag with 15 cloth: X moves 5 with no toast")
	# Finding: the stack label does not look at the bag.
	var none: Dictionary = route9_step("chest_full_en", "X on out:cloth: nothing fits").game
	check(none.stacks.has(["out:cloth:stack", "Move stack (20)"]) and int(none.used_slots) == 20 and Play.stack_amount(full_bag9(none.inventory), none.chest, "cloth", false, 20) == 0,
		"with 20 of 20 slots the button says Move stack (20) and moves 0")
	# Finding: the hint line does not name X.
	var chest_hints: Array = []
	for id in ["chest_en", "chest_full_en"]:
		for s in route9_run(id).steps:
			if s.game.menu == "chest":
				chest_hints.append(s.game.hint)
	check(chest_hints.size() == 28 and chest_hints.all(func(h): return h == hint and not h.contains("X")), "28 chest menu reads (%d): the hint is %s, with no X" % [chest_hints.size(), hint])
	# Finding: an emptied row sends the focus to the first button.
	for p in [["chest_en", "X on in:wood: the rest", "in:stone"], ["chest_en", "A on in:stone:stack: a stack", "out:cloth"], ["chest_en", "A on out:cloth:stack: the rest", "in:cloth"]]:
		var s := route9_step(p[0], p[1])
		check(s.game.focus_key == p[2] and s.menu_ids[0] == p[2], "%s: the focus goes to the first button, %s" % [p[1], p[2]])
	# Finding: an emptied chest item stays at 0.
	var last := route9_step("chest_en", "A on out:cloth:stack: the rest")
	check(last.game.chest.has("cloth") and int(last.game.chest.cloth) == 0 and not last.menu_ids.has("out:cloth"), "the chest keeps cloth at 0 and shows no row for it")
	# Finding: the toast's 4 seconds do not run in the menu.
	var full: Array = route9_run("chest_full_en").steps
	var after_fail: Array = full.slice(full.map(func(s): return s.label).find("X on out:cloth: nothing fits"))
	check(after_fail.filter(func(s): return s.game.menu == "chest").all(func(s): return float(s.game.toast.time) == 4.0) and float(after_fail[-1].game.toast.time) < 4.0,
		"the bag-full toast stays at 4 seconds while the menu is open")
	return true


# ======================================================================
# Tenth slice: a drop inside a room (play_rules.gd, its last section).
# fixtures/room_route.json comes from browser 0.6 played in headless Chromium
# by a synthetic pad (fixtures/room_route.cjs).
# ======================================================================

const RUNS10 := ["room_en", "outdoor_en"]
const SHOTS10 := ["g7_47_room_below_bed.png", "g7_48_room_left_of_chest.png", "g7_49_room_first_floor_after_down.png",
	"g7_50_room_second_floor_drop.png", "g7_51_room_drop_outdoors.png"]
const ROOM10 := "prefab-home"
const W10 := 5000.0
## The frames inside a room after the first of each log, where the lock comes from.
const CHECKED10 := 2041


func route10_run(id: String) -> Dictionary:
	for r in route10.get("runs", []):
		if r.id == id:
			return r
	return {}


func route10_step(id: String, label: String) -> Dictionary:
	for s in route10_run(id).get("steps", []):
		if s.label == label:
			return s
	return {}


## Numbers read from the recording are compared within 1e-9 of their size:
## Godot can read a 17-digit number one bit off.
static func near10(a, b) -> bool:
	return absf(float(a) - float(b)) <= 1e-9 * maxf(1.0, absf(float(a)))


## The model.js item names (model.js:5), read from the file.
func names10() -> Dictionary:
	var md := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/model.js")).split("\n")
	var line: String = md[4]
	var body := line.substr(line.find("{") + 1, line.find("}") - line.find("{") - 1)
	var re := RegEx.new()
	re.compile("(\\w+):'([^']*)'")
	var out := {}
	for m in re.search_all(body):
		out[m.get_string(1)] = m.get_string(2)
	return out


## A label is a list of tr sources; each goes through tr and they are joined.
func label10(parts: Array) -> String:
	var s := ""
	for p in parts:
		s += table5().translate(p)
	return s


## The room's furniture on a floor, as every record on that floor read it.
func items10(level: int) -> Array:
	for s in route10_run("room_en").get("steps", []):
		var g: Dictionary = s.game
		if g.interior != null and int(g.interior.level) == level:
			return g.scene.map(func(b): return {"type": b.type, "x": b.x, "y": b.y, "room": ROOM10, "level": level})
	return []


## The lock a frame log starts from: the recorded lock, with the ref of the
## candidate in the same place, or a lock that matches none.
static func lock_from10(cands: Array, f: Dictionary):
	if f.lk == null:
		return null
	for c in cands:
		if c.kind == f.lk and near10(c.x, f.lx) and near10(c.y, f.ly):
			return {"kind": c.kind, "ref": c.ref, "x": c.x, "y": c.y}
	return {"kind": f.lk, "ref": -1, "x": f.lx, "y": f.ly}


func test_room_route_present() -> bool:
	check(str(route10.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route10.get("chromium"))
	same(route10.get("sources", {}), route9.get("sources", {}), "the tenth slice's runs read the six files the ninth slice's runs read")
	same(route10.get("runs", []).map(func(r): return r.id), RUNS10, "2 browser runs")
	var steps := 0
	var frames := 0
	var shots: Array = []
	for r in route10.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
		check(r.inputs.all(func(x): return ["pad", "axes", "record"].has(x[0])), r.id + ": the synthetic pad only, no keyboard and no clicks")
		same(r.viewport, [1280, 720], r.id + ": the window size")
		check(r.lang == "en", r.id + ": English stored before the boot")
		check(r.steps[0].label == "A: the save continues" and r.steps[0].game.menu == null and r.loaded.interior == null, r.id + ": A continues the save first, outside a room")
		check(r.steps.all(func(s): return s.game.toast.writes != null), r.id + ": each record counts the toast's writes")
		for k in r.frames:
			var fr: Array = r.frames[k]
			var ok := fr.size() >= 18
			for i in fr.size():
				ok = ok and int(fr[i].ds) >= 0 and int(fr[i].ds) < r.drop_sets.size() and (i == 0 or float(fr[i].t) > float(fr[i - 1].t))
				# No logged frame is paused, so the world age rises in each one.
				ok = ok and not fr[i].p and (i == 0 or float(fr[i].age) > float(fr[i - 1].age))
			check(ok, "%s %s: %d logged frames, their times and world ages rise, none paused, each names a drop set" % [r.id, k, fr.size()])
			frames += fr.size()
		shots.append_array(r.shots)
	check(steps == 99, "99 recorded steps (%d)" % steps)
	check(frames == 2166, "2166 logged frames (%d)" % frames)
	same(shots, SHOTS10, "5 screenshots")
	for f in shots:
		check(FileAccess.file_exists("res://evidence/" + f), "evidence/%s is in the package" % f)
	var cjs := FileAccess.get_file_as_string("res://fixtures/room_route.cjs")
	check(cjs.contains("get currentTarget(){return currentTarget},get targetLock(){return targetLock}") and cjs.contains("if (window.__gen !== gen || !window.__logging) return;")
		and cjs.contains("new MutationObserver("), "the route reads the target and the lock, logs frames and counts toast writes")
	# The prepared state, as the runs' about says.
	var a: Dictionary = route10_run("room_en").loaded
	same([a.home, a.inventory, a.used_slots, a.bag_slots, a.world_age, a.time], [{"level": 2, "x": 24, "y": 33, "order": null}, {"fiber": 340, "wood": 3, "stone": 1}, 19, 20, W10, 10],
		"room_en starts with a level 2 home, 340 fiber, 3 wood and 1 stone (19 of 20 slots), world age 5000 and time 10")
	same(a.drops, [{"id": "berries", "amount": 1, "x": 96, "y": 176, "inCave": false, "caveKind": "forest", "room": ROOM10, "level": 0, "expires": W10 + 8}],
		"room_en starts with one drop in the home, 1 berries that expires at 5008")
	var b: Dictionary = route10_run("outdoor_en").loaded
	same(b.drops.map(func(d): return [d.id, d.x, d.y, d.room, d.level, d.expires]), [["stone", 700, 930, ROOM10, 0, W10 + 600], ["wood", 720, 952, null, 0, W10 + 600]],
		"outdoor_en starts with a stone that has a room and a wood that has none")
	return true


func test_room_drop_rule() -> bool:
	var made := 0
	for r in route10.get("runs", []):
		var steps: Array = r.steps
		for i in range(1, steps.size()):
			var s: Dictionary = steps[i]
			if not s.label.begins_with("A on drop:"):
				continue
			var id: String = s.label.trim_prefix("A on drop:").split(":")[0]
			var g: Dictionary = steps[i - 1].game
			var room = g.interior.id if g.interior != null else null
			var level: int = int(g.interior.level) if g.interior != null else 0
			var res := Play.drop_item(full_bag9(g.inventory), id, g.player, g.aim, float(g.world_age), room, level, false, "forest")
			check(res.ok, s.label + ": the bag has one to drop")
			same(nonzero9(res.inventory), s.game.inventory, s.label + ": one fewer in the bag")
			var want: Array = g.drops.duplicate()
			want.append(res.drop)
			var got: Array = s.game.drops
			var ok: bool = got.size() == want.size()
			for j in mini(got.size(), want.size()):
				for k in want[j]:
					ok = ok and got[j].has(k) and (near10(got[j][k], want[j][k]) if _is_number(want[j][k]) else got[j][k] == want[j][k])
				ok = ok and got[j].size() == want[j].size()
			check(ok, "%s: the drop is 20 px ahead at (%.2f, %.2f) on floor %d, expires %.2f (%s)" % [s.label, res.drop.x, res.drop.y, level + 1, res.drop.expires, JSON.stringify(got[-1])])
			check(s.game.bag_feedback == table5().translate(Play.DROPPED) and s.game.menu == "bag" and s.game.paused and float(s.game.world_age) == float(g.world_age),
				s.label + ": the bag says " + s.game.bag_feedback + " and no world time passes while it is open")
			made += 1
	check(made == 6, "6 drops from the bag: fiber, wood, wood, stone, wood, and wood on the second floor (%d)" % made)
	var bag := full_bag9({"wood": 1})
	check(not Play.drop_item(bag, "stone", {"x": 0, "y": 0}, {"x": 1, "y": 0}, 0.0, null, 0, false, "").ok and not Play.drop_item(bag, "nothing", {"x": 0, "y": 0}, {"x": 1, "y": 0}, 0.0, null, 0, false, "").ok,
		"none in the bag, or no such item: nothing is dropped")
	var cave := Play.drop_item(bag, "wood", {"x": 10, "y": 20}, {"x": 0, "y": 1}, 7.5, null, 0, true, "")
	same([cave.drop.x, cave.drop.y, cave.drop.inCave, cave.drop.caveKind, cave.drop.room, cave.drop.level, cave.drop.expires, cave.inventory.wood], [10, 40, true, "forest", null, 0, 607.5, 0],
		"in a cave with no kind the drop says forest; it expires 600 world seconds on")
	return true


func test_room_targets_rule() -> bool:
	var names := names10()
	var r := route10_run("room_en")
	same(items10(0).map(func(b): return [b.type, b.x, b.y]), [["bed", 3, 3], ["chest", 8, 3], ["stairs", 9, 6]], "the first floor has the bed, the chest and the stairs enterHouse adds for a level 2 home")
	check(items10(1).is_empty(), "the second floor has no furniture and no stairs up")
	var scenes_same := true
	for s in r.steps:
		if s.game.interior != null:
			scenes_same = scenes_same and diff(s.game.scene.map(func(b): return [b.type, b.x, b.y]), items10(int(s.game.interior.level)).map(func(b): return [b.type, b.x, b.y])) == ""
	check(scenes_same, "every record on a floor reads the same furniture")
	var items: Array = items10(0) + items10(1)
	# Every logged frame inside: the target and the lock from the frame before.
	var checked := 0
	var wrong := 0
	var kinds := {}
	for k in r.frames:
		var lock = null
		var seeded := false
		for f in r.frames[k]:
			if int(f.lv) < 0:
				seeded = false
				continue
			var p := {"x": f.x, "y": f.y}
			var cands := Play.room_candidates(p, r.drop_sets[int(f.ds)], items, ROOM10, int(f.lv), names)
			if not seeded:
				lock = lock_from10(cands, f)
				seeded = true
				continue
			var out := Play.choose(cands, p, {"x": f.ax, "y": f.ay}, lock)
			var t = out.target
			var ok: bool = (t == null and f.tk == null and f.lk == null) or (t != null and t.kind == f.tk and near10(t.x, f.tx) and near10(t.y, f.ty) and f.lk == t.kind and near10(f.lx, t.x) and near10(f.ly, t.y))
			if not ok:
				wrong += 1
				if wrong <= 4:
					printerr("  %s frame %s: module %s, browser %s %s" % [k, f.t, JSON.stringify(t), f.tk, f.lk])
			checked += 1
			kinds[str(f.tk)] = kinds.get(str(f.tk), 0) + 1
			lock = out.lock
	check(wrong == 0 and checked == CHECKED10, "%d logged frames inside, after the first of each log (%d): the module picks the browser's target and lock (%d differ)" % [CHECKED10, checked, wrong])
	same(kinds.keys().map(func(x): return x).filter(func(x): return true).size(), 6, "the frames see 6 kinds: a drop, the bed, the chest, the stairs, the way out and none (%s)" % JSON.stringify(kinds))
	# Every record inside with a target: the candidate, its distance and label.
	var labels := {}
	var reads := 0
	for s in r.steps:
		var g: Dictionary = s.game
		if g.interior == null or g.menu != null or g.target == null:
			continue
		var cands := Play.room_candidates(g.player, g.drops, items, ROOM10, int(g.interior.level), names)
		var hit := cands.filter(func(c): return c.kind == g.target.kind and near10(c.x, g.target.x) and near10(c.y, g.target.y))
		check(hit.size() == 1 and near10(hit[0].d, g.target.d) and label10(hit[0].label) == g.target.label and g.prompt.text == "A / E \u00b7 " + g.target.label and g.prompt.target == g.target.kind,
			"%s: %s at %.1f px, %s" % [s.label, g.target.kind, float(g.target.d), g.target.label])
		labels[g.target.label] = true
		reads += 1
	check(reads == 36, "36 records inside with a target (%d)" % reads)
	same(labels.keys(), ["Go outside", "Pick up Plant fibre", "Pick up Wood", "Rest in bed", "Open storage chest", "Pick up Stone", "Go upstairs", "Go downstairs"], "the 8 labels seen inside")
	same([label10(["Ava hoiukast"]), label10([Play.ROOM_LABELS.stairs]), label10([Play.ROOM_LABELS.bed]), label10([Play.EXIT_DOWN]), label10([Play.EXIT_OUT]), label10([Play.ROOM_DROP_PREFIX, names.fiber])],
		["Open storage chest", "Go upstairs", "Rest in bed", "Go downstairs", "Go outside", "Pick up Plant fibre"], "the module's labels in English")
	# Outside: the room filter and the drawing.
	var st: Dictionary = route10_step("outdoor_en", "walked to (700, 936), 6 px from the stone").game
	var stone: Dictionary = st.drops[0]
	var wood: Dictionary = st.drops[1]
	check(stone.id == "stone" and wood.id == "wood" and not Play.outdoor_drop(stone, false, "forest") and Play.outdoor_drop(wood, false, "forest"),
		"outside, the stone with a room is no candidate and the wood with none is")
	var ds: float = Play._dist(float(st.player.x), float(st.player.y), float(stone.x), float(stone.y))
	var read_en := {}
	for k in names:
		read_en[k] = table5().translate(names[k])
	var out_en: String = table5().translate(Play.outdoor_label(wood, read_en))
	check(ds < Play.DROP_RANGE and st.target.kind == "drop" and near10(st.target.x, wood.x) and st.target.label == out_en and st.target.label == "Pick up wood (1)" and Play.outdoor_label(wood, names) == "Korja puit (1)",
		"%.2f px from the stone the target is the wood: %s (module: %s; in Estonian %s)" % [ds, st.target.label, out_en, Play.outdoor_label(wood, names)])
	var after: Dictionary = route10_step("outdoor_en", "A next to the stone").game
	check(after.target == null and after.prompt.text == table5().translate("A / E \u00b7 H\u00fcppa") and after.drops.size() == 1 and after.drops[0].id == "stone",
		"with the wood picked up there is no target, though the stone lies %.2f px away: %s" % [Play._dist(float(after.player.x), float(after.player.y), float(stone.x), float(stone.y)), after.prompt.text])
	check(not Play.drawn(stone, false, "forest", null, 0) and Play.drawn(wood, false, "forest", null, 0) and Play.drawn(stone, false, "forest", ROOM10, 0) and not Play.drawn(stone, false, "forest", ROOM10, 1)
		and not Play.drawn(wood, true, "forest", null, 0) and not Play.drawn(stone, false, "forest", "room-b", 0), "a drop is drawn only in its place, room and floor (game.js:855)")
	check(Play.outdoor_drop({"inCave": true, "caveKind": null, "room": null}, true, "forest") and not Play.outdoor_drop({"inCave": true, "caveKind": "desert", "room": null}, true, "forest")
		and not Play.outdoor_drop({"inCave": false, "room": null}, true, "forest"), "in a cave a drop needs the cave's kind, forest when unset")
	# Direct cases the run did not reach: no place on floor 2 lay within 45 px of
	# the first floor's furniture, and no two drops were in range at once.
	var spot := {"x": 112.0, "y": 140.0}
	var floor1 := Play.room_candidates(spot, [], items10(0), ROOM10, 0, names)
	var floor2 := Play.room_candidates(spot, [], items10(0), ROOM10, 1, names)
	check(floor1.any(func(c): return c.kind == "bed") and not floor2.any(func(c): return c.kind == "bed"),
		"the first floor's bed is a candidate at (112, 140) on the first floor and not on the second (sameScene, model.js:127)")
	var p2 := {"x": 100.0, "y": 100.0}
	var a2 := {"x": 1.0, "y": 0.0}
	var two := Play.room_candidates(p2, [{"id": "wood", "amount": 1, "x": 110.0, "y": 100.0, "room": ROOM10, "level": 0}, {"id": "stone", "amount": 1, "x": 100.0, "y": 107.0, "room": ROOM10, "level": 0}], [], ROOM10, 0, names)
	var held := Play.choose(two, p2, a2, {"kind": "drop", "ref": 1, "x": 100.0, "y": 107.0})
	var gone := Play.choose(two, p2, a2, {"kind": "drop", "ref": 2, "x": 90.0, "y": 90.0})
	check(two.size() == 2 and Play.score(two[0], p2, a2) == 6.0 and Play.score(two[1], p2, a2) == 7.0 and held.target.ref == 1 and gone.target.ref == 0,
		"two drops in range: the locked stone (7) stays against the wood (6); a lock on a drop that is gone gives the wood")
	return true


func test_room_pickup_rule() -> bool:
	var picks := 0
	var refused := 0
	for r in route10.get("runs", []):
		var steps: Array = r.steps
		for i in range(1, steps.size()):
			var before: Dictionary = steps[i - 1].game
			var s: Dictionary = steps[i]
			if not s.label.begins_with("A") or before.menu != null or before.target == null or before.target.kind != "drop":
				continue
			var index := -1
			for j in before.drops.size():
				if near10(before.drops[j].x, before.target.x) and near10(before.drops[j].y, before.target.y):
					index = j
			var res := Play.pick_up(full_bag9(before.inventory), int(before.bag_slots), before.drops, index)
			same([nonzero9(res.inventory), res.drops.size()], [s.game.inventory, s.game.drops.size()], s.label + ": the bag and the drops")
			check(diff(res.drops, s.game.drops) == "" or res.drops.size() == s.game.drops.size() and range(res.drops.size()).all(func(j): return near10(res.drops[j].x, s.game.drops[j].x)),
				s.label + ": the drops left")
			check(table5().translate(res.toast) == s.game.toast.text and int(s.game.toast.writes) == int(before.toast.writes) + 1, s.label + ": one toast, " + s.game.toast.text)
			picks += 1
			if not res.ok:
				refused += 1
	check(picks == 7 and refused == 1, "7 presses of A on a drop, 1 refused (%d, %d)" % [picks, refused])
	var full: Dictionary = route10_step("room_en", "A left of the chest: the stone with a full bag").game
	var fit: Dictionary = route10_step("room_en", "A: the wood in the middle with a full bag").game
	check(int(full.used_slots) == 20 and full.toast.text == "Backpack full." and full.drops.any(func(d): return d.id == "stone") and not full.inventory.has("stone"),
		"with 20 of 20 slots the stone needs a new slot: Backpack full., the stone stays")
	check(int(fit.used_slots) == 20 and int(fit.inventory.wood) == 3 and fit.toast.text == "You picked up your items.", "with 20 of 20 slots the wood fits its stack of 2: picked up")
	check(table5().translate(Play.BAG_FULL) == "Backpack full." and table5().translate(Play.BAG_FULL_TOAST) == "Backpack full. Make room or use a storage chest.",
		"A on a drop and a stack move into a full bag use two different texts")
	var three := Play.pick_up(full_bag9({"fiber": 380, "wood": 19}), 20, [{"id": "wood", "amount": 3}], 0)
	check(not three.ok and three.drops.size() == 1 and int(three.inventory.wood) == 19, "a drop of 3 (addOrDrop, game.js:345) is taken whole or not at all: 19 wood and 3 more need a slot")
	return true


func test_room_lifetime_rule() -> bool:
	var r := route10_run("room_en")
	var running := 0
	var stale := 0
	for k in r.frames:
		for f in r.frames[k]:
			running += 1
			for d in r.drop_sets[int(f.ds)]:
				if float(d.expires) <= float(f.age):
					stale += 1
	check(running == 2123 and stale == 0, "in all %d frames of room_en no drop is kept at or past its expires" % running)
	var fr: Array = r.frames.expire
	var last := -1
	for i in fr.size():
		if r.drop_sets[int(fr[i].ds)].size() == 1:
			last = i
	check(last > 0 and last + 1 < fr.size(), "the berries go during the log")
	var a: Dictionary = fr[last]
	var b: Dictionary = fr[last + 1]
	check(float(a.age) < W10 + 8 and float(b.age) >= W10 + 8 and r.drop_sets[int(b.ds)].is_empty() and int(a.ds) == 0,
		"the berries from the save are kept at world age %.4f and gone at %.4f (expires 5008)" % [float(a.age), float(b.age)])
	same([Play.keep_drops(r.drop_sets[int(a.ds)], float(a.age)).size(), Play.keep_drops(r.drop_sets[int(a.ds)], float(b.age)).size(), Play.keep_drops(r.drop_sets[int(a.ds)], W10 + 8).size()], [1, 0, 0],
		"keep_drops keeps a drop while expires is above the world age, and not at it")
	for p in [["bed_a", 2, 2], ["sleep_1", 1, 0]]:
		var fs: Array = r.frames[p[0]]
		var j := -1
		for i in range(1, fs.size()):
			if float(fs[i].age) - float(fs[i - 1].age) > 100.0:
				j = i
		var x: Dictionary = fs[j - 1]
		var y: Dictionary = fs[j]
		var sl := Play.sleep(float(x.age), float(x.time), int(x.day))
		check(j > 5 and absf(float(y.age) - (float(sl.world_age) + float(y.time))) < 1e-6 and int(y.day) == int(sl.day) and float(y.time) < 0.05,
			"%s: the rest takes the world age from %.3f to %.3f, 360 less the time %.3f, plus the frame's %.4f s" % [p[0], float(x.age), float(y.age), float(x.time), float(y.time)])
		var kept := Play.keep_drops(r.drop_sets[int(x.ds)], float(y.age))
		check(r.drop_sets[int(x.ds)].size() == p[1] and kept.size() == p[2] and r.drop_sets[int(y.ds)].size() == p[2], "%s: %d drops before the rest, %d after it in the same frame" % [p[0], p[1], p[2]])
	var fiber: Dictionary = r.drop_sets.filter(func(s): return s.size() == 1 and s[0].id == "fiber")[0][0]
	check(absf(float(fiber.expires) - 600.0 - 5009.7) < 0.1 and float(r.frames.bed_a[-1].age) < float(fiber.expires) and float(r.frames.sleep_1[-1].age) >= float(fiber.expires),
		"the fiber made at world age %.2f lasts the first night (%.2f) and not the second (%.2f)" % [float(fiber.expires) - 600.0, float(r.frames.bed_a[-1].age), float(r.frames.sleep_1[-1].age)])
	return true


func test_room_findings() -> bool:
	var js := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/game.js")).split("\n")
	var md := FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../../src/model.js")).split("\n")
	var names := names10()
	check(md[3] == "export const DROP_LIFETIME = 600;" and Play.DROP_LIFETIME == 600.0, "model.js:4: drops live 600 world seconds")
	check(md[81].ends_with("s.drops=(s.drops||[]).filter(d=>d.expires>s.worldAge);}"), "model.js:82: advanceTime keeps drops whose expires is above the world age")
	check(md[85] == "export function dropItem(s,id,x,y,inCave=false){if(!s.inventory[id])return false;s.inventory[id]--;s.drops.push({id,amount:1,x,y,inCave,caveKind:s.caveKind||'forest',room:s.interior?.id||null,level:s.interior?.level||0,expires:(s.worldAge||0)+DROP_LIFETIME});return true;}",
		"model.js:86: dropItem")
	check(md[126] == "export function sameScene(a,b){return (a.room||null)===(b.interior?.id||null)&&(a.level||0)===(b.interior?.level||0);}", "model.js:127: sameScene")
	check(js[65].contains("$('bagDrop').onclick=()=>{if(dropItem(state,id,state.player.x+aim.x*20,state.player.y+aim.y*20,state.inCave)){bagFeedback=tr('Panid \u00fche maha. A / E korjab selle tagasi.');"), "game.js:66: the bag's Drop, 20 px ahead")
	check(js[363].contains("for(const drop of state.drops.filter(d=>!!d.inCave===state.inCave&&(!d.inCave||(d.caveKind||'forest')===(state.caveKind||'forest'))&&!d.room))candidate('drop',drop.x,drop.y,40,tr`Korja ${names[drop.id].toLowerCase()} (${drop.amount})`,drop);"),
		"game.js:364: outside, no drop with a room; one template with the amount")
	check(js[383].contains("else if(t.kind==='drop'){if(addItem(state,t.ref.id,t.ref.amount)){state.drops.splice(state.drops.indexOf(t.ref),1);notify(tr('Korjasid oma asjad \u00fcles.'));refresh();save();}else notify(tr('Seljakott on t\u00e4is.'));}"),
		"game.js:384: A on a drop")
	check(js[619] == " for(const d of state.drops.filter(d=>d.room===state.interior.id&&(d.level||0)===state.interior.level)){const distance=Math.hypot(p.x-d.x,p.y-d.y);if(distance<40)targets.push({kind:'drop',x:d.x,y:d.y,d:distance,ref:d,label:tr('Korja ')+names[d.id]});}",
		"game.js:620: drops of this room and floor under 40 px; two tr calls, no amount")
	check(js[620].begins_with(" for(const b of worldItems()){const d=Math.hypot(p.x-(b.x+.5)*32,p.y-(b.y+.5)*32);if(d<45&&['chest','stairs','bed','fire','furnace'].includes(b.type))")
		and js[620].contains("label:{chest:tr('Ava hoiukast'),stairs:tr('Mine j\u00e4rgmisele korrusele'),bed:tr('Puhka voodis'),fire:tr('Valmista toitu'),furnace:tr('Sulata')}[b.type]});}"), "game.js:621: the furniture under 45 px")
	check(js[621] == " if(Math.hypot(p.x-6*32,p.y-8*32)<50)targets.push({kind:'houseExit',x:6*32,y:8*32,d:Math.hypot(p.x-6*32,p.y-8*32),label:state.interior.level?tr('Mine alumisele korrusele'):tr('Mine \u00f5ue')});" and js[622] == " return chooseTarget(targets);",
		"game.js:622 and :623: the way out under 50 px, then chooseTarget")
	check(js[355].contains("score=c=>{const n=c.d||1,dot=((c.x-p.x)*aim.x+(c.y-p.y)*aim.y)/n;") and js[355].ends_with("return c.d-dot*4-(toolMatch&&!hasInteraction?18:0)+(resource&&hasInteraction?8:0);};")
		and js[356].contains("held=candidates.find(c=>c.kind===targetLock?.kind&&c.ref===targetLock?.ref&&c.x===targetLock?.x&&c.y===targetLock?.y);") and js[357] == " const chosen=held&&score(held)<=score(best)+2?held:best;targetLock=chosen;return chosen;",
		"game.js:356 to :358: the score and the lock")
	check(js[854].contains("&&(d.room||null)===(state.interior?.id||null)&&(d.level||0)===(state.interior?.level||0)))push(d.x,d.y,"), "game.js:855: drops drawn in their room and floor")
	check(js[881].contains("const pad=readPad();") and js[881].contains("update(dt,pad);") and js[565].contains("else if(pressed(0))interact();"), "game.js:882 and :566: A is read before the frame's update")
	# Finding: inside, the label has no amount and keeps the name as written.
	check(route10_step("room_en", "walked to the middle (192, 176)").game.drops.size() == 1 and route10_step("room_en", "B").game.target.label == "Pick up Plant fibre"
		and route10_step("outdoor_en", "A: the save continues").game.target.label == "Pick up wood (1)", "inside: Pick up Plant fibre; outside: Pick up wood (1)")
	# Finding: a drop on the bed is shadowed by the lock below the bed.
	var bed: Dictionary = route10_step("room_en", "the wood dropped on the bed").game
	var items: Array = items10(0) + items10(1)
	var cands := Play.room_candidates(bed.player, bed.drops, items, ROOM10, 0, names)
	var on_bed: Dictionary = cands.filter(func(c): return c.kind == "drop")[0]
	var bed_c: Dictionary = cands.filter(func(c): return c.kind == "bed")[0]
	var s_drop := Play.score(on_bed, bed.player, bed.aim)
	var s_bed := Play.score(bed_c, bed.player, bed.aim)
	check(s_drop < s_bed and s_bed <= s_drop + 2.0 and bed.target.kind == "bed" and on_bed.x >= 96 and on_bed.x < 128 and on_bed.y >= 96 and on_bed.y < 128,
		"the wood lands on the bed's tile at (%.1f, %.1f); it scores %.2f against the bed's %.2f, and the locked bed stays the target" % [on_bed.x, on_bed.y, s_drop, s_bed])
	check(route10_step("room_en", "A below the bed").game.toast.text == "GOOD MORNING!" and route10_step("room_en", "right of the bed, facing left").game.target.kind == "drop",
		"so A rests; from the bed's right side the wood is the target")
	# Finding: a drop under the chest loses to the chest on the score.
	var chest: Dictionary = route10_step("room_en", "the stone dropped under the chest").game
	var cc := Play.room_candidates(chest.player, chest.drops, items, ROOM10, 0, names)
	var under: Dictionary = cc.filter(func(c): return c.kind == "drop" and c.x > 200)[0]
	var chest_c: Dictionary = cc.filter(func(c): return c.kind == "chest")[0]
	check(Play.score(under, chest.player, chest.aim) > Play.score(chest_c, chest.player, chest.aim) + 2.0 and chest.target.kind == "chest" and under.x >= 256 and under.x < 288 and under.y >= 96 and under.y < 128,
		"the stone lands in the chest's tile at (%.1f, %.1f) and scores %.2f against the chest's %.2f: A opens the chest" % [under.x, under.y, Play.score(under, chest.player, chest.aim), Play.score(chest_c, chest.player, chest.aim)])
	# Finding: the floor filter is what sends Simm outside.
	var down: Dictionary = route10_step("room_en", "A on the second floor: down").game
	var up_drop: Dictionary = down.drops.filter(func(d): return int(d.level) == 1)[0]
	var as_floor1 := up_drop.duplicate()
	as_floor1.level = 0
	var with_filter := Play.choose(Play.room_candidates(down.player, down.drops, items, ROOM10, 0, names), down.player, down.aim, null)
	var without := Play.choose(Play.room_candidates(down.player, [as_floor1], items, ROOM10, 0, names), down.player, down.aim, null)
	check(down.target.kind == "houseExit" and with_filter.target.kind == "houseExit" and without.target.kind == "drop" and route10_step("room_en", "A on the first floor: outside").game.interior == null,
		"back on the first floor the second floor's wood lies %.1f px away; without the floor filter it would be the target, with it A goes outside" % Play._dist(float(down.player.x), float(down.player.y), float(up_drop.x), float(up_drop.y)))
	# Finding: drops with a room stay while Simm is outside.
	var out: Dictionary = route10_step("room_en", "outside for a second").game
	var back: Dictionary = route10_run("room_en").steps.filter(func(s): return s.label == "A at the stairs")[1].game
	check(out.interior == null and out.drops.size() == 2 and out.drops.all(func(d): return d.room == ROOM10) and out.target.kind == "prefab" and route10_run("room_en").frames.outside.all(func(f): return int(f.lv) == -1),
		"outside, the fiber on the first floor and the wood on the second stay in the save's drops")
	check(back.interior.level == 1 and back.target.kind == "drop" and back.target.label == "Pick up Wood", "back in and up the stairs, the second floor's wood is the target again")
	# The ledger: the four parts that waited for a drop in a room point at this slice's rows.
	var ledger: Dictionary = _load("res://fixtures/gap_ledger.json")
	var drop_parts: Array = []
	var open_parts := 0
	for entry in ledger.get("rows", []):
		for part in entry.parts:
			if part.kind == "open":
				open_parts += 1
			if str(part.part).begins_with("a drop inside a room"):
				drop_parts.append([entry.id, part.kind, part.get("rows", [])])
	same(drop_parts, [["G4-18", "rows", ["G7-94..G7-99"]], ["G4-19", "rows", ["G7-95", "G7-96", "G7-98"]], ["G4B-16", "rows", ["G7-95", "G7-96", "G7-98"]], ["G6-112", "rows", ["G7-94..G7-99"]]],
		"the ledger's four drop parts point at G7-94 to G7-99")
	check(open_parts == int(ledger.counts.parts_by_kind.open) and open_parts <= 8, "%d open parts are left in the ledger, as its counts say; the tenth slice left 8" % open_parts)
	return true


# ---------- Eleventh slice: the demo scene ----------
#
# demo/page_demo.tscn is the project's main scene. These tests put it in the
# tree with its own frames off, send it Godot input events (keys, pad buttons,
# pad axes, mouse moves, clicks and the wheel) through its handle_event, step its
# frames by hand at 60 a second, and check that what it shows is what the
# GAME-007 modules give for the same state.

const DemoScene := preload("res://demo/page_demo.tscn")
const DemoScript := preload("res://demo/page_demo.gd")
const DEMO_DT := 1.0 / 60.0
const DEMO_ROOM := "prefab-home"


func _d_new(p := 0):
	var s = DemoScene.instantiate()
	s.auto_frames = false
	root.add_child(s)
	s.setup()
	if p != 0:
		s.load_preset(p)
	return s


func _d_done(s) -> void:
	root.remove_child(s)
	s.free()


func _d_key(s, k: int, down := true, echo := false) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = down
	e.echo = echo
	s.handle_event(e)


## A key pressed and let go, then one frame.
func _d_tap(s, k: int) -> void:
	_d_key(s, k)
	_d_key(s, k, false)
	s.tick(DEMO_DT)


func _d_pad(s, b: int, down := true) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = down
	s.handle_event(e)


## A pad button held for one frame and let go the next.
func _d_press(s, b: int) -> void:
	_d_pad(s, b)
	s.tick(DEMO_DT)
	_d_pad(s, b, false)
	s.tick(DEMO_DT)


func _d_axis(s, a: int, v: float) -> void:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = v
	s.handle_event(e)


func _d_frames(s, n: int) -> void:
	for i in n:
		s.tick(DEMO_DT)


func _d_mouse(s, pos: Vector2, rel: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = pos
	e.relative = rel
	s.handle_event(e)


func _d_click(s, pos: Vector2) -> void:
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.position = pos
		e.pressed = down
		s.handle_event(e)


func _d_wheel(s, up: bool) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN
	e.position = Vector2(640, 360)
	e.pressed = true
	s.handle_event(e)


func _d_box(s, id: String) -> Rect2:
	for b in s.buttons():
		if b[0] == id:
			return b[1]
	return Rect2()


## A click in the middle of a button the page shows; false when it shows none.
func _d_click_on(s, id: String) -> bool:
	var r := _d_box(s, id)
	if r.size == Vector2.ZERO:
		return false
	_d_click(s, r.get_center())
	return true


func _d_ids(s) -> Array:
	return s.buttons().map(func(b): return b[0])


func _d_labels(s) -> Array:
	return s.buttons().map(func(b): return b[2])


## Holds a key for n frames and checks each frame against the modules: the
## target and lock are play_rules.gd's choose from the frame's candidates and the
## lock before the frame, and Simm never stands in a wall or solid furniture.
func _d_walk(s, k: int, n: int, wl: Dictionary) -> void:
	_d_key(s, k)
	for i in n:
		var lock_before = s.lock
		s.tick(DEMO_DT)
		wl.frames += 1
		var p: Dictionary = s.st.player
		var inter: Dictionary = s.st.interior
		var cands := Play.room_candidates(p, s.st.drops, s.st.roomItems, str(inter.id), int(inter.level), DemoScript.NAMES)
		var want := Play.choose(cands, p, s.aim, lock_before)
		if diff(s.target, want.target) != "" or diff(s.lock, want.lock) != "":
			wl.target_misses += 1
		if terrain.blocked({"state": s.st}, float(p.x), float(p.y), false, false):
			wl.in_walls += 1
		wl.xs.append(float(p.x))
		wl.ys.append(float(p.y))
		if s.target != null:
			wl.kinds[str(s.target.kind)] = true
	_d_key(s, k, false)


## A stick value as Godot's pad event carries it (single precision).
func _d_f32(v: float) -> float:
	var e := InputEventJoypadMotion.new()
	e.axis_value = v
	return e.axis_value


func _d_log() -> Dictionary:
	return {"frames": 0, "target_misses": 0, "in_walls": 0, "xs": [], "ys": [], "kinds": {}}


func _d_round(v) -> Variant:
	return JSON.parse_string(JSON.stringify(v))


func test_demo_scene_present() -> bool:
	same(ProjectSettings.get_setting("application/run/main_scene"), "res://demo/page_demo.tscn", "the project's main scene is the demo page")
	var src := FileAccess.get_file_as_string("res://demo/page_demo.gd")
	var ascii := src.length() > 0
	for i in src.length():
		if src.unicode_at(i) > 127:
			ascii = false
	check(ascii, "the demo script is ASCII; its texts are \\u escapes")
	var rx := RegEx.new()
	rx.compile("res://[A-Za-z0-9_/.]+")
	var paths := []
	for m in rx.search_all(src):
		if not (m.get_string() in paths):
			paths.append(m.get_string())
	paths.sort()
	same(paths, ["res://a11y_rules.gd", "res://fixtures/browser_i18n.json", "res://fixtures/browser_options.json", "res://fixtures/browser_saves.json",
		"res://fixtures/real_terrain.gd", "res://hud_rules.gd", "res://i18n_rules.gd", "res://input_rules.gd", "res://options_rules.gd",
		"res://play_rules.gd", "res://save_rules.gd", "res://title_rules.gd"], "the demo loads the eight modules, the terrain copy and three fixtures, nothing else")
	for word in ["randi", "randf", "RandomNumberGenerator", "seed(", "user://", "FileAccess.WRITE", "FileAccess.open", "Time.get_", "OS.get_"]:
		check(not src.contains(word), "the demo script has no %s: no random, no clock and nothing written to disk" % word)
	var T: Dictionary = TitleScreen.TEXT.en
	var s = _d_new()
	same([s.page_loads, s.preset, s.memory.is_empty(), s.view().lang, s.view().page_lang], [1, 0, true, "en", A11y.page_lang("en", true)],
		"the default path is preset 1: one page load with nothing in memory, in English")
	var want := [[T.start, T.intro, T.ready, false, []], [T["continue"], T.intro_found, T.ready, false, ["simm-save-v1"]],
		[T.start, T.intro, T.art_failed, true, []], [T["continue"], T.intro_found, T.ready, false, ["simm-save-v1"]]]
	for p in 4:
		_d_tap(s, DemoScript.PRESETS[p])
		var v: Dictionary = s.view()
		var tv: Dictionary = s.title.view()
		same([v.phase, v.preset, v.title.start, v.title.intro, v.title.load_status, v.title.disabled, v.memory_keys],
			["title", p, tv.start_text, tv.intro, tv.load_status, tv.start_disabled, want[p][4]], "F%d: the title shows what title_rules.gd gives for the preset" % (p + 1))
		same([v.title.start, v.title.intro, v.title.load_status, v.title.disabled], want[p].slice(0, 4), "F%d: the title texts are 0.6's" % (p + 1))
		same(v.buttons, [["startButton", tv.start_text], ["newGameButton", T.new_game], ["lang_en", "English"], ["lang_et", "Eesti"]], "F%d: the title's four buttons" % (p + 1))
		same([s.title.start_disabled, s.title.new_disabled], [p == 2, p == 2], "F%d: the start and new game buttons are off only when the art fails" % (p + 1))
	# The prepared room of F4.
	var room = SaveRules.load_save(s.memory["simm-save-v1"], fresh(), start_player(), terrain).state
	same([room.inventory.fiber, room.inventory.wood, room.inventory.stone, room.worldAge, room.time, room.day, room.interior.id, room.drops.size(), room.drops[0].expires],
		[340, 3, 1, 5000, 10, 4, DEMO_ROOM, 1, 5008], "F4's save loads in save_rules.gd as the tenth slice's room: 19 of 20 slots, world age 5000, one berries drop to 5008")
	_d_done(s)
	return true


func test_demo_title_by_keys_and_pad() -> bool:
	var T: Dictionary = TitleScreen.TEXT.en
	var s = _d_new()
	_d_tap(s, KEY_ENTER)
	var v: Dictionary = s.view()
	same([v.phase, v.toast.text, v.toast.hidden, v.player, v.target.kind, v.prompt], ["play", T.welcome_new, false, [192.0, 240.0], "houseExit", "A / E \u00b7 Go outside"],
		"Enter starts the fresh page: 0.6's first toast, Simm at the home's entry, the way out is the target")
	same([s.st.inventory, s.st.day, s.title.save_found], [fresh().inventory, 1, false], "the fresh page plays 0.6's fresh state")
	check(not s.memory.has("simm-save-v1"), "a start without a save writes no save")
	# Pad A starts on the frame it goes down; held on, it does not also use the target.
	_d_tap(s, KEY_F1)
	_d_pad(s, JOY_BUTTON_A)
	s.tick(DEMO_DT)
	check(s.phase() == "play", "pad A starts the game on the frame it goes down")
	_d_frames(s, 20)
	_d_pad(s, JOY_BUTTON_A, false)
	s.tick(DEMO_DT)
	check(s.demo_note == "" and s.target != null and s.target.kind == "houseExit", "A held on from the title does not use the way out (one pad history for the page)")
	_d_press(s, JOY_BUTTON_A)
	check(s.demo_note.contains("no outside"), "the next A press uses the way out; the demo says it does not lead outside")
	# Pad Y with a save asks first.
	_d_tap(s, KEY_F2)
	_d_press(s, JOY_BUTTON_Y)
	v = s.view()
	same([v.phase, v.question, v.buttons, s.title.focus], ["title", true, [["cancelNewGame", T.cancelNewGame], ["confirmNewGame", T.confirmNewGame]], "cancelNewGame"],
		"Y with a save opens 0.6's question on its first button")
	_d_press(s, JOY_BUTTON_DPAD_RIGHT)
	check(s.title.focus == "confirmNewGame", "d-pad right moves to the second button")
	_d_press(s, JOY_BUTTON_DPAD_LEFT)
	check(s.title.focus == "cancelNewGame", "d-pad left moves back")
	_d_press(s, JOY_BUTTON_B)
	check(s.view().question == false and s.phase() == "title", "B closes the question")
	_d_press(s, JOY_BUTTON_Y)
	_d_tap(s, KEY_ESCAPE)
	check(s.view().question == false and s.phase() == "title", "Esc closes the question")
	_d_press(s, JOY_BUTTON_Y)
	_d_tap(s, KEY_RIGHT)
	check(s.title.focus == "confirmNewGame", "the right arrow moves to the second button")
	_d_press(s, JOY_BUTTON_A)
	v = s.view()
	same([v.phase, v.question, v.toast.text, v.player, s.st.inventory, s.st.day], ["play", false, T.new_adventure, [192.0, 240.0], fresh().inventory, 1],
		"A on Yes starts a new game: 0.6's toast and fresh state, Simm in the home")
	var saved = SaveRules.load_save(s.memory["simm-save-v1"], fresh(), start_player(), terrain)
	same([s.memory["simm-save-v1"] == s.title.store, saved.save_found, saved.state.day, saved.state.inventory], [true, true, 1, fresh().inventory],
		"the new game is saved at once (game.js:206), and save_rules.gd loads it")
	# The mouse.
	_d_tap(s, KEY_F1)
	check(_d_click_on(s, "startButton") and s.phase() == "play", "a click on the start button starts")
	_d_tap(s, KEY_F4)
	check(_d_click_on(s, "newGameButton") and s.view().question and s.phase() == "title", "a click on New game with a save asks first")
	check(_d_click_on(s, "confirmNewGame") and s.phase() == "play" and s.view().toast.text == T.new_adventure, "a click on Yes starts the new game")
	# The art does not load: nothing starts.
	_d_tap(s, KEY_F3)
	_d_tap(s, KEY_ENTER)
	_d_press(s, JOY_BUTTON_A)
	_d_press(s, JOY_BUTTON_Y)
	_d_click_on(s, "startButton")
	_d_click_on(s, "newGameButton")
	v = s.view()
	same([v.phase, v.question, v.title.load_status, v.title.disabled], ["title", false, T.art_failed, true], "with the art failed, Enter, A, Y and both clicks start nothing")
	# The language on the title.
	_d_tap(s, KEY_F1)
	_d_click_on(s, "lang_et")
	v = s.view()
	same([v.lang, v.page_lang, v.title.start, v.title.load_status, s.memory.get("simm-language")], ["et", A11y.page_lang("et", true), TitleScreen.TEXT.et.start, TitleScreen.TEXT.et.ready, "et"],
		"Eesti on the title turns the page Estonian and stores the language")
	_d_tap(s, KEY_F9)
	same([s.view().lang, s.view().title.start], ["et", TitleScreen.TEXT.et.start], "a reload keeps the stored language")
	_d_click_on(s, "lang_en")
	same([s.view().lang, s.memory.get("simm-language")], ["en", "en"], "English turns it back")
	_d_done(s)
	return true


func test_demo_pause_and_options() -> bool:
	var s = _d_new(3)
	_d_tap(s, KEY_ENTER)
	var saves_before: int = s.saves_written
	_d_press(s, JOY_BUTTON_START)
	var v: Dictionary = s.view()
	same([v.menu, v.focus, v.prompt_hidden, _d_ids(s)], ["pause", "resumeGame", true, ["closeModal"] + Options.PAUSE_BUTTONS], "pad Menu opens 0.6's pause menu on Resume")
	same(_d_labels(s).slice(1), Options.PAUSE_BUTTONS.map(func(id): return s.opts.t("button_" + id)), "the pause buttons carry options_rules.gd's labels")
	check(s.saves_written == saves_before + 1, "the pause menu saves (game.js:290)")
	var loaded = SaveRules.load_save(s.memory["simm-save-v1"], fresh(), start_player(), terrain).state
	same(_d_round([loaded.player, loaded.inventory, loaded.day, loaded.worldAge, loaded.drops]), _d_round([s.st.player, s.st.inventory, s.st.day, s.st.worldAge, s.st.drops]),
		"save_rules.gd loads the pause save back as the state on screen")
	same([s.outline_of("resumeGame"), s.outline_of("pauseHelp")], [A11y.outline(true, false), []], "the focused button has a11y_rules.gd's outline; the others none")
	# The moves: options_rules.gd's move_menu on 0.6's own boxes.
	var rects: Array = _load("res://fixtures/browser_options.json").moves.pause.rects
	var dirs := [[JOY_BUTTON_DPAD_DOWN, 0, 1], [JOY_BUTTON_DPAD_DOWN, 0, 1], [JOY_BUTTON_DPAD_RIGHT, 1, 0], [JOY_BUTTON_DPAD_UP, 0, -1], [JOY_BUTTON_DPAD_LEFT, -1, 0],
		[JOY_BUTTON_DPAD_DOWN, 0, 1], [JOY_BUTTON_DPAD_DOWN, 0, 1], [JOY_BUTTON_DPAD_DOWN, 0, 1], [JOY_BUTTON_DPAD_RIGHT, 1, 0], [JOY_BUTTON_DPAD_DOWN, 0, 1]]
	var misses := 0
	var seen := {}
	for d in dirs:
		var before: int = s.opts.menu_index
		_d_press(s, d[0])
		var want := Options.move_menu(rects, before, d[1], d[2])
		if s.opts.menu_index != want or s.opts.focus != Options.PAUSE_BUTTONS[want]:
			misses += 1
		seen[s.opts.focus] = true
	check(misses == 0 and seen.size() >= 5, "10 d-pad presses move as move_menu does on 0.6's boxes (%d misses, %d buttons reached)" % [misses, seen.size()])
	misses = 0
	for k in [[KEY_UP, 0, -1], [KEY_LEFT, -1, 0], [KEY_S, 0, 1], [KEY_D, 1, 0], [KEY_W, 0, -1]]:
		var before: int = s.opts.menu_index
		_d_tap(s, k[0])
		if s.opts.menu_index != Options.move_menu(rects, before, k[1], k[2]):
			misses += 1
	check(misses == 0, "the arrows and WASD move the same way (%d misses)" % misses)
	# The language page and Eesti.
	check(_d_click_on(s, "pauseLanguage"), "the pause menu shows a Language button")
	same([s.view().menu, _d_ids(s), s.opts.focus], ["language", ["closeModal", "en", "et"], "en"], "it opens the language page on English")
	_d_press(s, JOY_BUTTON_DPAD_RIGHT)
	check(s.opts.focus == "en", "0.6's two language boxes are one above the other: right finds nothing")
	_d_press(s, JOY_BUTTON_DPAD_DOWN)
	check(s.opts.focus == "et", "down moves to Eesti")
	_d_press(s, JOY_BUTTON_A)
	v = s.view()
	same([v.lang, v.page_lang, s.memory.get("simm-language"), v.menu], ["et", A11y.page_lang("et", true), "et", "language"], "A on Eesti turns the page Estonian, stores it, and the page opens again")
	same(_d_labels(s).slice(1), [s.opts.t("button_en"), s.opts.t("button_et")], "the language page's labels are options_rules.gd's in Estonian")
	same(v.prompt, "A / E \u00b7 " + Play.EXIT_OUT, "the prompt is 0.6's own Estonian text")
	same([v.hud, v.refresh], [Hud.hud(s.hud_state(), "et"), Hud.refresh(s.st.tools, 0, s.st.inventory, 20, 0, 1, null, "et")], "the HUD is hud_rules.gd's in Estonian")
	_d_tap(s, KEY_ESCAPE)
	same([s.view().menu, s.opts.focus, s.opts.paused], [null, "game", false], "Esc closes the menu")
	same(_d_ids(s), ["zoomOut", "zoomIn", "audioButton", "fullscreenButton", "helpButton", "languageButton", "pauseButton"], "playing, the HUD buttons show")
	_d_click_on(s, "languageButton")
	_d_click_on(s, "en")
	same([s.view().lang, s.memory.get("simm-language")], ["en", "en"], "the HUD's language button and a click on English turn it back")
	_d_click_on(s, "closeModal")
	check(s.view().menu == null, "a click on the close cross closes the menu")
	# Zoom by keys, the wheel and the HUD buttons.
	var zooms := []
	for step in [["key", KEY_EQUAL, 1.0], ["wheel", true, 1.0], ["click", "zoomIn", 1.0], ["click", "zoomOut", -1.0], ["key", KEY_MINUS, -1.0], ["wheel", false, -1.0]]:
		var z0: float = s.opts.zoom
		if step[0] == "key":
			_d_tap(s, step[1])
		elif step[0] == "wheel":
			_d_wheel(s, step[1])
		else:
			_d_click_on(s, step[1])
		var size: float = Options.WHEEL_STEP if step[0] == "wheel" else Options.ZOOM_STEP
		var want := Options.clamp_zoom(z0 + step[2] * size)
		zooms.append(s.opts.zoom == want and s.memory.get("simm-zoom") == Options.js_number_text(want) and s.opts.view().hud.zoomValue == Options.zoom_text(want)
			and diff(s.view_box(), Options.view_size(1280.0, 720.0, want)) == "")
	same(zooms, [true, true, true, true, true, true], "+ and -, the wheel and the HUD buttons zoom as options_rules.gd does; the stored zoom and the view follow")
	# Sound and fullscreen.
	_d_click_on(s, "audioButton")
	same([s.opts.audio_pressed, _d_labels(s)[2]], [true, s.opts.t("audio_on")], "the sound button turns sound on and says so")
	_d_click_on(s, "audioButton")
	same([s.opts.audio_pressed, _d_labels(s)[2]], [false, s.opts.t("audio_off")], "and off again")
	_d_click_on(s, "fullscreenButton")
	check(s.opts.fullscreen, "the fullscreen button asks for fullscreen (the window itself does not change; demo)")
	_d_click_on(s, "fullscreenButton")
	check(not s.opts.fullscreen, "and leaves it")
	# Help, and A closes it.
	_d_click_on(s, "helpButton")
	v = s.view()
	same([v.menu, _d_ids(s), v.modal.notes], ["help", ["closeModal"], Options.TEXT.en.help_notes], "the help page shows 0.6's notes and only the close cross")
	_d_press(s, JOY_BUTTON_A)
	check(s.view().menu == null, "A closes the help page")
	# The pause menu's zoom reset.
	_d_tap(s, KEY_ESCAPE)
	_d_click_on(s, "pauseZoomReset")
	same([s.opts.zoom, s.memory.get("simm-zoom")], [Options.ZOOM_DEFAULT, Options.js_number_text(Options.ZOOM_DEFAULT)], "Reset zoom in the pause menu")
	_d_click_on(s, "pauseZoomIn")
	_d_click_on(s, "resumeGame")
	check(s.view().menu == null and absf(s.opts.zoom - (Options.ZOOM_DEFAULT + Options.ZOOM_STEP)) < 1e-12, "Zoom in, then Resume")
	# A reload keeps the stored zoom and language and the save.
	_d_click_on(s, "languageButton")
	_d_click_on(s, "et")
	_d_tap(s, KEY_ESCAPE)
	var player: Array = [float(s.st.player.x), float(s.st.player.y)]
	var zoom_before: float = s.opts.zoom
	_d_tap(s, KEY_F9)
	v = s.view()
	same([v.phase, v.lang, v.title.start, s.opts.zoom], ["title", "et", TitleScreen.TEXT.et["continue"], zoom_before], "F9 reloads from memory: the title in Estonian, the zoom kept")
	_d_tap(s, KEY_ENTER)
	same([s.view().player, s.view().toast.text], [player, TitleScreen.TEXT.et.welcome_back], "Enter goes on where the save left off")
	_d_done(s)
	return true


func test_demo_hud_and_toasts() -> bool:
	var s = _d_new(3)
	var plain := Hud.Hud.new()
	same(s.view().controller, plain.controller_text, "before the first frame the controller line is the page's own text")
	s.tick(DEMO_DT)
	plain.controller(false, "en")
	same(s.view().controller, plain.controller_text, "after a frame with no pad it is hud_rules.gd's keyboard line in English")
	_d_key(s, KEY_ENTER)
	_d_key(s, KEY_ENTER, false)
	var v: Dictionary = s.view()
	same([v.hud, v.refresh], [Hud.hud(s.hud_state(), "en"), Hud.refresh(s.st.tools, 0, s.st.inventory, 20, 0, 1, null, "en")], "the HUD and the bar are hud_rules.gd's for the state")
	same([v.hud.hearts, v.hud.day, v.refresh.bag], [Hud.hearts_text(5, 5), Hud.clock(10, 4, "en").day, "19/20"], "5 hearts, day 4, 19 of 20 slots")
	# The toast counts down only in running frames.
	var ref := Hud.Hud.new()
	ref.notify(TitleScreen.TEXT.en.welcome_back)
	_d_frames(s, 30)
	for i in 30:
		ref.frame(DEMO_DT)
	same([s.hud.toast_text, s.hud.toast_time, s.hud.toast_hidden], [ref.toast_text, ref.toast_time, ref.toast_hidden], "after 30 frames the toast is where hud_rules.gd's Hud is")
	var t0: float = s.st.time
	var age0: float = s.st.worldAge
	var toast0: float = s.hud.toast_time
	_d_tap(s, KEY_ESCAPE)
	_d_frames(s, 120)
	same([s.st.time, s.st.worldAge, s.hud.toast_time], [t0, age0, toast0], "2 s in the pause menu: the clock, the world age and the toast stand still")
	_d_key(s, KEY_ESCAPE)
	_d_key(s, KEY_ESCAPE, false)
	var t := t0
	var h: float = s.st.hunger
	for i in 250:
		s.tick(DEMO_DT)
		ref.frame(DEMO_DT)
		t += DEMO_DT
		h = maxf(0.0, h - DEMO_DT * 0.045)
	same([s.st.time, s.st.hunger, s.hud.toast_hidden, ref.toast_hidden], [t, h, true, true], "250 more running frames: the clock and hunger move as model.js:82 does, and the toast has gone after 4 s in all")
	# Night and morning.
	s.st["time"] = 299.95
	_d_frames(s, 6)
	same([s.hud.toast_text, s.view().hud.sun], ["Night has fallen. A fire, torch and home protect you.", Hud.clock(s.st.time, 4, "en").sun], "at 300 the night toast shows and the clock turns to night")
	s.st["time"] = 359.95
	_d_frames(s, 6)
	same([s.hud.toast_text, s.st.day, s.st.time < 1.0], ["A new day! You survived the night.", 5, true], "at 360 the day turns and 0.6's new day toast shows")
	# Tools.
	_d_tap(s, KEY_3)
	same([s.hud.toast_text, s.tool], [Hud.TEXT.en.craft_first, 0], "3 asks for a tool Simm does not have: refused with hud_rules.gd's toast")
	_d_tap(s, KEY_2)
	check(s.tool == 1 and s.view().refresh.hotbar[1].cls.contains("active"), "2 picks the axe")
	_d_press(s, JOY_BUTTON_RIGHT_SHOULDER)
	check(s.tool == Hud.cycle_tool(s.st.tools, 1, 1), "RB cycles as hud_rules.gd does (%d)" % s.tool)
	_d_press(s, JOY_BUTTON_LEFT_SHOULDER)
	check(s.tool == Hud.cycle_tool(s.st.tools, Hud.cycle_tool(s.st.tools, 1, 1), -1), "LB cycles back")
	var pad := Hud.Hud.new()
	pad.controller(true, "en")
	same(s.view().controller, pad.controller_text, "after a pad event the controller line is hud_rules.gd's pad line")
	# The camera does not turn in a room.
	_d_tap(s, KEY_Z)
	same([s.st.get("camera", 0), InputRules.rotate_camera(0, false, true, -1, "en").calls, str(s.log_lines[-1]).contains("refused")], [0, [], true], "Z in the room turns nothing, as input_rules.gd says")
	_d_done(s)
	return true


func test_demo_room_play() -> bool:
	var s = _d_new(3)
	_d_press(s, JOY_BUTTON_A)
	check(s.phase() == "play" and s.view().player == [192.0, 240.0], "pad A starts F4's room at the entry")
	# The bag's Drop.
	_d_tap(s, KEY_I)
	var v: Dictionary = s.view()
	var names := {}
	for k in DemoScript.NAMES:
		names[k] = s.tr_text(DemoScript.NAMES[k])
	same([v.menu, s.opts.actions_run, v.bag], ["bag", false, A11y.bag_labels({"wood": 3, "stone": 1, "fiber": 340}, names)], "I opens the bag; its labels are a11y_rules.gd's")
	var inv: Dictionary = s.st.inventory.duplicate()
	var stone: int = s.bag_items().find("stone")
	for i in stone:
		_d_tap(s, KEY_DOWN)
	var want := Play.drop_item(inv, "stone", s.st.player, s.aim, float(s.st.worldAge), DEMO_ROOM, 0, false, s.st.get("caveKind"))
	_d_tap(s, KEY_ENTER)
	same([s.st.drops[-1], s.st.inventory, s.bag_feedback], [want.drop, want.inventory, "Dropped one on the ground. Pick it up again with A / E."], "Enter on the stone drops it as play_rules.gd's drop_item does, with 0.6's note")
	same([want.drop.x, want.drop.y], [212.0, 240.0], "the stone lies 20 px ahead of Simm, at (212, 240)")
	_d_tap(s, KEY_ESCAPE)
	check(s.view().menu == null and s.opts.actions_run, "Esc closes the bag")
	var exit_c: Dictionary = Play.room_candidates(s.st.player, s.st.drops, s.st.roomItems, DEMO_ROOM, 0, DemoScript.NAMES).filter(func(c): return c.kind == "houseExit")[0]
	var stone_c: Dictionary = Play.room_candidates(s.st.player, s.st.drops, s.st.roomItems, DEMO_ROOM, 0, DemoScript.NAMES).filter(func(c): return c.kind == "drop" and c.ref == s.st.drops.size() - 1)[0]
	same([Play.score(stone_c, s.st.player, s.aim), Play.score(exit_c, s.st.player, s.aim), s.target.kind], [16.0, 16.0, "houseExit"],
		"the stone and the way out both score 16; the locked way out stays the target, as 0.6 keeps a lock within 2")
	# Walking: every frame's target is choose's, and Simm never stands in a wall.
	var wl := _d_log()
	_d_walk(s, KEY_D, 12, wl)
	v = s.view()
	same([v.target.kind, v.target.label, v.prompt], ["drop", "Pick up Stone", "A / E \u00b7 Pick up Stone"], "a step right and the stone is the target")
	# A full bag refuses the pick-up.
	while Play.used_slots(s.st.inventory) < 20:
		s.st.inventory["fiber"] = int(s.st.inventory.fiber) + 20
	_d_tap(s, KEY_E)
	check(s.hud.toast_text == "Backpack full." and s.st.drops.any(func(d): return d.id == "stone"), "with 20 of 20 slots used, E leaves the stone and says Backpack full.")
	s.st.inventory["fiber"] = 340
	_d_tap(s, KEY_E)
	check(s.hud.toast_text == "You picked up your items." and int(s.st.inventory.get("stone", 0)) == 1 and not s.st.drops.any(func(d): return d.id == "stone"), "with room, E picks the stone up")
	# The berries go at world age 5008.
	var keeps := 0
	var wrong := 0
	for i in 600:
		s.tick(DEMO_DT)
		var has: bool = s.st.drops.any(func(d): return d.id == "berries")
		if has != (5008.0 > float(s.st.worldAge)):
			wrong += 1
		if has:
			keeps += 1
	check(wrong == 0 and keeps > 0 and keeps < 600, "the berries stay while the world age is under 5008 and go after it (%d frames kept, %d wrong)" % [keeps, wrong])
	# Up to the bed, then right to the chest, down and back to the way out.
	_d_walk(s, KEY_W, 72, wl)
	_d_walk(s, KEY_A, 40, wl)
	check(s.target != null and s.target.kind == "bed", "up and left, the bed is the target")
	var before := {"age": float(s.st.worldAge), "time": float(s.st.time), "day": int(s.st.day), "saves": int(s.saves_written)}
	_d_key(s, KEY_E)
	_d_key(s, KEY_E, false)
	var sleep := Play.sleep(before.age, before.time, before.day)
	same([s.st.worldAge, s.st.time, s.st.day, s.hud.toast_text, s.saves_written], [sleep.world_age, sleep.time, sleep.day, "GOOD MORNING!", before.saves + 1],
		"E at the bed sleeps to morning as play_rules.gd's sleep does, saves and says GOOD MORNING!")
	same(SaveRules.load_save(s.memory["simm-save-v1"], fresh(), start_player(), terrain).state.day, sleep.day, "the morning save loads with the new day")
	_d_walk(s, KEY_D, 150, wl)
	check(s.target != null and s.target.kind == "chest", "right along the wall, the chest is the target")
	_d_tap(s, KEY_E)
	same([s.view().menu, _d_ids(s)], ["chest", ["closeModal"]], "E opens the chest (its moves are the ninth slice's; demo)")
	_d_tap(s, KEY_ESCAPE)
	_d_walk(s, KEY_S, 120, wl)
	_d_walk(s, KEY_A, 34, wl)
	check(s.target != null and s.target.kind == "houseExit", "down and left, the way out is the target")
	_d_tap(s, KEY_E)
	check(s.demo_note.contains("no outside"), "E on the way out gives the demo's note")
	# Up and left at once: against the left wall Simm slides up it (x step, then y step at the new x, game.js:502).
	var first: int = wl.xs.size()
	_d_key(s, KEY_A)
	_d_walk(s, KEY_W, 150, wl)
	_d_key(s, KEY_A, false)
	var slides := 0
	for i in range(first + 1, wl.xs.size()):
		if wl.xs[i] == wl.xs[i - 1] and wl.ys[i] < wl.ys[i - 1]:
			slides += 1
	check(slides >= 10, "up and left together, Simm slides up the wall for %d frames once the wall stops the left step" % slides)
	var xs: Array = wl.xs.duplicate()
	var ys: Array = wl.ys.duplicate()
	xs.sort()
	ys.sort()
	check(wl.target_misses == 0 and wl.in_walls == 0 and wl.frames == 578, "in %d walking frames the target and lock were choose's every frame and Simm never stood in a wall or furniture (%d misses, %d in walls)" % [wl.frames, wl.target_misses, wl.in_walls])
	check(xs[0] >= 64.0 and xs[-1] <= 320.0 and ys[0] >= 64.0 and ys[-1] <= 256.0 and wl.kinds.keys().size() == 4,
		"Simm stayed between the walls (x %.2f to %.2f, y %.2f to %.2f) and met the drop, the bed, the chest and the way out" % [xs[0], xs[-1], ys[0], ys[-1]])
	_d_done(s)
	return true


func test_demo_pointer_and_reload() -> bool:
	var s = _d_new(3)
	_d_tap(s, KEY_ENTER)
	# The pointer aims.
	var vs := Options.view_size(1280.0, 720.0, s.opts.zoom)
	var corner := Vector2(192.0, 160.0) - Vector2(vs.width, vs.height) / 2.0
	var pos := Vector2(400.0, 150.0)
	var world := InputRules.pointer_world(pos.x, pos.y, {"left": 0.0, "top": 0.0, "width": 1280.0, "height": 720.0}, vs.width, vs.height, corner.x, corner.y, 0, false, func(_x, _y): return 0)
	var want := InputRules.pointer_move(3.0, 0.0, world, 192.0, 240.0, 1)
	_d_mouse(s, pos, Vector2(3, 0))
	same([s.aim.x, s.aim.y, s.face, s.opts.input_mode], [want.aim[0], want.aim[1], want.face, want.input_mode], "a mouse move aims as input_rules.gd's pointer_move does")
	var to := Vector2(world[0] - 192.0, world[1] - 240.0).normalized()
	check(absf(to.x - s.aim.x) < 1e-6 and absf(to.y - s.aim.y) < 1e-6 and s.face == -1, "the aim points from Simm to the world point under the mouse, up and left")
	_d_mouse(s, pos, Vector2.ZERO)
	same([s.aim.x, s.aim.y], [want.aim[0], want.aim[1]], "a move of 0, 0 changes nothing")
	var aim_before: Dictionary = s.aim.duplicate()
	var wl := _d_log()
	_d_walk(s, KEY_D, 10, wl)
	same(s.aim, aim_before, "with the mouse aiming, walking does not move the aim")
	# Key up and blur.
	_d_key(s, KEY_D)
	_d_frames(s, 5)
	_d_key(s, KEY_D, false)
	var x: float = s.st.player.x
	_d_frames(s, 5)
	same([s.opts.keys.KeyD, s.st.player.x], [false, x], "key up leaves the key false and Simm stops")
	_d_key(s, KEY_S)
	_d_frames(s, 3)
	var saves: int = s.saves_written
	s.blur()
	var y: float = s.st.player.y
	_d_frames(s, 5)
	same([s.opts.keys, s.saves_written, s.st.player.y], [{}, saves + 1, y], "blur empties the keys and saves; Simm stops")
	_d_key(s, KEY_S, false)
	# Menu hover and click.
	_d_tap(s, KEY_ESCAPE)
	var help := _d_box(s, "pauseHelp")
	_d_mouse(s, help.get_center(), Vector2(1, 1))
	same([s.opts.focus, s.opts.menu_index], ["pauseHelp", Options.PAUSE_BUTTONS.find("pauseHelp")], "the mouse moving onto a pause button focuses it")
	_d_mouse(s, _d_box(s, "pauseNew").get_center(), Vector2.ZERO)
	same(s.opts.focus, "pauseHelp", "a pointer event with no movement does not")
	_d_wheel(s, true)
	check(absf(s.opts.zoom - Options.ZOOM_DEFAULT) < 1e-12, "the wheel does not zoom in a menu")
	_d_click_on(s, "pauseZoomIn")
	check(absf(s.opts.zoom - (Options.ZOOM_DEFAULT + Options.ZOOM_STEP)) < 1e-12, "a click on Zoom in zooms")
	_d_click_on(s, "resumeGame")
	_d_wheel(s, false)
	check(absf(s.opts.zoom - Options.clamp_zoom(Options.ZOOM_DEFAULT + Options.ZOOM_STEP - Options.WHEEL_STEP)) < 1e-12, "playing, the wheel down zooms out")
	# The pad's right stick aims and lets go of the pointer; the left stick moves Simm.
	check(s.pointer != null, "the mouse's point is kept")
	_d_axis(s, JOY_AXIS_RIGHT_X, 0.6)
	_d_axis(s, JOY_AXIS_RIGHT_Y, 0.8)
	s.tick(DEMO_DT)
	var rx := _d_f32(0.6)
	var ry := _d_f32(0.8)
	var n := Options.js_hypot(rx, ry)
	var turned := InputRules.rotate_vector(rx / n, ry / n, 0)
	same([s.aim.x, s.aim.y, s.face, s.pointer, s.pad_aimed], [turned[0], turned[1], 1, null, true], "the right stick aims down and right as game.js:573 does, turns Simm and lets go of the pointer")
	_d_axis(s, JOY_AXIS_RIGHT_X, 0.0)
	_d_axis(s, JOY_AXIS_RIGHT_Y, 0.0)
	_d_axis(s, JOY_AXIS_LEFT_X, -1.0)
	var x0: float = s.st.player.x
	_d_frames(s, 10)
	_d_axis(s, JOY_AXIS_LEFT_X, 0.0)
	_d_frames(s, 2)
	check(s.st.player.x < x0 - 10.0 and s.aim.x == -1.0 and s.aim.y == 0.0, "the left stick moves Simm left and the aim follows the move (%.2f to %.2f)" % [x0, s.st.player.x])
	# F5, F6 and F9.
	saves = s.saves_written
	_d_tap(s, KEY_F5)
	check(s.saves_written == saves + 1, "F5 saves to memory (demo)")
	check(s.st.drops.any(func(d): return d.id == "berries") == (float(s.st.worldAge) < 5008.0), "the berries are there while the world age is under 5008")
	var age: float = s.st.worldAge
	_d_tap(s, KEY_F6)
	check(absf(float(s.st.worldAge) - (age + 600.0 + DEMO_DT)) < 1e-9 and not s.st.drops.any(func(d): return d.id == "berries"), "F6 moves the world age 600 s on and the berries go (demo)")
	var keep: Variant = _d_round([s.st.player, s.st.inventory, s.st.day, s.st.drops, s.st.interior])
	var loads: int = s.page_loads
	_d_tap(s, KEY_F9)
	same([s.page_loads, s.phase(), s.view().title.start], [loads + 1, "title", TitleScreen.TEXT.en["continue"]], "F9 reloads the page from memory (demo)")
	_d_tap(s, KEY_ENTER)
	same(_d_round([s.st.player, s.st.inventory, s.st.day, s.st.drops, s.st.interior]), keep, "and the game goes on as it was saved")
	_d_done(s)
	return true


func test_demo_ledger() -> bool:
	var parts: Array = []
	var open_parts := 0
	for entry in ledger.get("rows", []):
		for part in entry.parts:
			if part.kind == "open":
				open_parts += 1
			if part.part == "a GAME-007 demo scene":
				parts.append([entry.id, part.kind, part.get("rows", [])])
	same(parts, [["G7-16", "rows", ["G7-103", "G7-104"]], ["G7-29", "rows", ["G7-105"]], ["G7-42", "rows", ["G7-106"]], ["G7-54", "rows", ["G7-104", "G7-108"]], ["G7-70", "rows", ["G7-105"]]],
		"the ledger's five demo scene parts point at this slice's rows")
	check(open_parts == int(ledger.counts.parts_by_kind.open) and open_parts <= 3, "%d open parts are left in the ledger, as its counts say; the eleventh slice left 3" % open_parts)
	return true


# ---------- Twelfth slice: the 2 open GAME-006 parts ----------

const RUNS12_SHORE := ["tie_row_lake", "tie_row_lake2", "tie_row_pond", "tie_column_lake", "tie_column_lake2", "tie_column_pond", "tie_column_sea",
	"tie_diagonal_lake", "tie_diagonal_lake2", "tie_diagonal_pond", "tie_diagonal_sea", "tie_many_lake", "tie_many_lake2", "tie_many_pond", "tie_many_sea",
	"float_broken_lake", "float_broken_lake2", "float_broken_sea", "no_tie_lake", "no_tie_lake2", "no_tie_pond", "no_tie_sea", "none_in_range_sea",
	"tie_row_first_blocked_lake"]
const SHOTS12 := ["g7_52_shore_tie_row_lake.png", "g7_52_shore_float_broken_sea.png", "g7_53_chest_rod_at_the_lake.png", "g7_54_chest_after_a_and_x.png"]
const TOOLS12 := ["hand", "axe", "pickaxe", "bow", "torch", "rod"]


func route12_run(id: String) -> Dictionary:
	for r in route12.get("runs", []):
		if r.id == id:
			return r
	return {}


## A double's 64 bits as big-endian hex, as the route writes them.
static func hex12(v: float) -> String:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_double(0, v)
	var s := ""
	for i in range(7, -1, -1):
		s += "%02x" % b[i]
	return s


## The scan page's state: save_pad_a outdoors, not in a boat, with the run's
## edits; a world for the terrain copy's blocked.
func world12(px: float, py: float, chest = null) -> Dictionary:
	var st := save9()
	st.inCave = false
	st.interior = null
	st.boatId = null
	st.effects = {}
	st.player.x = px
	st.player.y = py
	if chest != null:
		st.buildings.append({"type": "chest", "x": chest.x, "y": chest.y, "items": {}})
	return {"state": st}


func blocked12(w: Dictionary) -> Callable:
	return func(x: float, y: float) -> bool: return terrain.blocked(w, x, y, false, false)


func water12() -> Callable:
	return func(x: float, y: float) -> bool: return terrain.water(x, y)


func test_shore_route_present() -> bool:
	check(str(route12.get("chromium", "")).begins_with("158."), "the route names Chromium 158 (%s)" % route12.get("chromium"))
	same(route12.get("sources", {}), route10.get("sources", {}), "the twelfth slice's runs read the six files the tenth slice's runs read")
	var ids: Array = ["scan"]
	for k in RUNS12_SHORE:
		ids.append("shore_" + k)
	ids.append("chest_rod_en")
	same(route12.get("runs", []).map(func(r): return r.id), ids, "26 browser runs: the scan, 24 page loads in water and the chest run")
	var steps := 0
	var shots: Array = []
	for r in route12.get("runs", []):
		steps += r.steps.size()
		check(r.page_errors.is_empty(), r.id + ": no page errors in the browser")
		check(r.lang == "en", r.id + ": English stored before the boot")
		check(r.inputs.all(func(x): return ["pad", "record"].has(x[0])), r.id + ": the synthetic pad only, no keyboard, no clicks and no stick")
		check(r.inputs.filter(func(x): return x[0] == "record").size() == r.steps.size(), r.id + ": one record input for each step")
		if r.id != "scan":
			check(r.steps[0].label == "A: the save continues" and r.steps[0].game.started and r.loaded.started == false, r.id + ": the page loads on the title and A continues the save")
		shots.append_array(r.shots)
	check(steps == 45, "45 recorded steps (%d)" % steps)
	same(shots, SHOTS12, "4 screenshots")
	for f in shots:
		check(FileAccess.file_exists("res://evidence/" + f), "evidence/%s is in the package" % f)
	var cjs := FileAccess.get_file_as_string("res://fixtures/shore_chest_route.cjs")
	check(cjs.contains("blockedAt(x,y){return blocked(x,y)},waterAt(x,y){return water(x,y)}") and cjs.contains("get fishing(){return fishing}")
		and cjs.contains("Math.hypot(x - px, y - py)") and cjs.contains("b.setFloat64(0, v)"), "the route calls 0.6's own blocked and water, reads fishing and keeps each hypot's bits")
	var scan: Dictionary = route12_run("scan").get("found", {})
	same([int(scan.counts.places), int(scan.counts.no_tie), int(scan.counts.tie_row), int(scan.counts.tie_column), int(scan.counts.tie_diagonal), int(scan.counts.tie_many), int(scan.counts.float_broken)],
		[4498, 3247, 84, 788, 224, 131, 24], "the scan: 4498 places in water within the bounds and 5 tiles of open ground; 3247 with one nearest centre, 1227 with a tie, 24 broken by Math.hypot's rounding")
	return true


func test_shore_tie_rule() -> bool:
	var moved := 0
	var differs_from_rows := []
	for k in RUNS12_SHORE:
		var r := route12_run("shore_" + k)
		var c: Dictionary = r.case
		var w := world12(float(c.px), float(c.py), c.get("chest", null))
		var p: Dictionary = r.loaded.player
		check(float(p.x) == float(c.px) and float(p.y) == float(c.py) and r.loaded.in_water and r.loaded.boat == null, k + ": the page loads with Simm in water at the edited place, not in a boat")
		var got := Play.recover_shore(w.state.player, true, false, water12(), blocked12(w))
		var end: Dictionary = r.steps[0].game.player
		check(got.x == float(end.x) and got.y == float(end.y), "%s: recover_shore gives (%s, %s), the browser (%s, %s)" % [k, got.x, got.y, end.x, end.y])
		if got.x != float(c.px) or got.y != float(c.py):
			moved += 1
		check(r.steps[0].game.in_water == (k == "none_in_range_sea"), k + ": after A Simm is on open ground, except with no open centre in range")
		if c.get("next", []).is_empty():
			continue
		var pts := Play.shore_points(float(c.px), float(c.py), blocked12(w))
		check(pts.size() == int(c.open), "%s: %d open centres, as 0.6 found (%d)" % [k, pts.size(), int(c.open)])
		var ok := true
		for i in c.next.size():
			var q: Dictionary = c.next[i]
			ok = ok and i < pts.size() and pts[i].x == float(q.x) and pts[i].y == float(q.y) and hex12(pts[i].d) == q.h
		check(ok, k + ": the first 6 centres in 0.6's order, each distance equal to Math.hypot's to the bit")
		var rows: Array = c.nearest.duplicate()
		rows.sort_custom(func(a, b): return float(a.y) < float(b.y) or (float(a.y) == float(b.y) and float(a.x) < float(b.x)))
		var exact_e := true
		for q in c.nearest:
			exact_e = exact_e and int(q.e) == int(pow(float(q.x) - float(c.px), 2) + pow(float(q.y) - float(c.py), 2))
		check(exact_e, k + ": the nearest centres' squared distances, in whole pixels")
		if c.kind.begins_with("tie"):
			check(float(end.x) == float(rows[0].x) and float(end.y) == float(rows[0].y), k + ": the tie goes to the upper row, then the left tile")
			check(c.nearest.all(func(q): return q.h == c.nearest[0].h), k + ": the tied distances are the same double")
		if c.kind == "float_broken":
			check(c.nearest[0].h != c.nearest[1].h and Play.js_hypot(float(c.nearest[0].x) - float(c.px), float(c.nearest[0].y) - float(c.py)) < Play.js_hypot(float(c.nearest[1].x) - float(c.px), float(c.nearest[1].y) - float(c.py)),
				k + ": the equal squared distances give doubles one unit apart in the last place, and the smaller wins")
			var plain := func(q): return sqrt(pow(float(q.x) - float(c.px), 2) + pow(float(q.y) - float(c.py), 2))
			check(plain.call(c.nearest[0]) == plain.call(c.nearest[1]), k + ": sqrt(dx * dx + dy * dy) gives the same double for both")
			if float(end.x) != float(rows[0].x) or float(end.y) != float(rows[0].y):
				differs_from_rows.append(k)
	check(moved == 23, "23 of 24 loads move Simm (%d)" % moved)
	same(differs_from_rows, ["float_broken_sea"], "in one of the three Math.hypot cases the winner is not the first in row order, so a plain square root with row order would pick the other centre")
	# The chest on the first of a row tie: the other tied centre wins.
	var blocked_run := route12_run("shore_tie_row_first_blocked_lake")
	same(blocked_run.steps[0].game.player, {"x": 464, "y": 336}, "with a chest on (432, 336) the other tied centre (464, 336) wins in the browser")
	# The guards of game.js:465, direct cases.
	var w2 := world12(448.0, 368.0)
	same(Play.recover_shore(w2.state.player, false, false, water12(), blocked12(w2)), {"x": 448.0, "y": 368.0}, "not outdoors: Simm stays")
	same(Play.recover_shore(w2.state.player, true, true, water12(), blocked12(w2)), {"x": 448.0, "y": 368.0}, "in a boat: Simm stays")
	same(Play.recover_shore({"x": 432.0, "y": 336.0}, true, false, water12(), blocked12(w2)), {"x": 432.0, "y": 336.0}, "on open ground: Simm stays")
	check(not bool(water12().call(440.0, 330.0)), "(440, 330), off the centre of the same tile, is dry")
	same(Play.recover_shore({"x": 440.0, "y": 330.0}, true, false, water12(), blocked12(w2)), {"x": 440.0, "y": 330.0}, "on dry ground off a tile centre: Simm stays, not drawn to (432, 336)")
	return true


## The scan of the route, run on the terrain copy: the same places, kinds and
## first places as 0.6's own blocked, water and Math.hypot gave.
func test_shore_scan_counts() -> bool:
	var scan: Dictionary = route12_run("scan").found
	var w := world12(0.0, 0.0)
	var blocked := blocked12(w)
	var WW := 192
	var HH := 144
	var wet := []
	for ty in HH:
		var row := []
		for tx in WW:
			row.append(terrain.water((tx + 0.5) * 32, (ty + 0.5) * 32))
		wet.append(row)
	var near_dry := func(tx: int, ty: int) -> bool:
		for dy in range(-5, 6):
			for dx in range(-5, 6):
				var y := ty + dy
				var x := tx + dx
				if y >= 0 and y < HH and x >= 0 and x < WW and not wet[y][x]:
					return true
		return false
	var region := func(tx: int, ty: int) -> String:
		if Play.js_hypot((tx - 15) / 6.0, (ty - 19) / 8.0) < 2:
			return "lake"
		if Play.js_hypot((tx - 53) / 6.0, (ty - 39) / 6.0) < 2:
			return "lake2"
		if Play.js_hypot(tx - 110, ty - 65) < 6:
			return "pond"
		return "sea"
	var counts := {"places": 0}
	var kinds := {}
	for ty in HH:
		for tx in WW:
			if not wet[ty][tx]:
				continue
			for o in [[16, 16], [0, 16], [16, 0], [0, 0]]:
				var px: float = tx * 32 + o[0]
				var py: float = ty * 32 + o[1]
				if not terrain.water(px, py) or px < 60 or py < 70 or px > WW * 32 - 38 or py > HH * 32 - 60:
					continue
				if not near_dry.call(tx, ty):
					continue
				var pts := Play.shore_points(px, py, blocked)
				if pts.is_empty():
					continue
				counts.places += 1
				var emin := INF
				for q in pts:
					emin = minf(emin, pow(q.x - px, 2) + pow(q.y - py, 2))
				var exact := pts.filter(func(q): return pow(q.x - px, 2) + pow(q.y - py, 2) == emin)
				var flt := pts.filter(func(q): return q.d == pts[0].d)
				var kind := ""
				if exact.size() == 1:
					kind = "no_tie"
				elif flt.size() != exact.size():
					kind = "float_broken"
				elif exact.size() >= 3:
					kind = "tie_many"
				elif exact[0].y == exact[1].y:
					kind = "tie_row"
				elif exact[0].x == exact[1].x:
					kind = "tie_column"
				else:
					kind = "tie_diagonal"
				var key: String = kind + "_" + region.call(tx, ty)
				counts[kind] = counts.get(kind, 0) + 1
				counts[key] = counts.get(key, 0) + 1
				if not kinds.has(key):
					kinds[key] = {"px": px, "py": py, "first": [pts[0].x, pts[0].y]}
	var want := {}
	for k in scan.counts:
		want[k] = int(scan.counts[k])
	same(counts, want, "the counts of each kind in each water body equal the browser's (%d places)" % counts.places)
	var firsts_ok := true
	for k in kinds:
		var b = scan.kinds.get(k, null)
		firsts_ok = firsts_ok and b != null and float(b.px) == kinds[k].px and float(b.py) == kinds[k].py and float(b.first.x) == kinds[k].first[0] and float(b.first.y) == kinds[k].first[1]
	check(firsts_ok and kinds.size() + 1 == scan.kinds.size(), "the first place of each of the %d kinds and its winner equal the browser's" % kinds.size())
	return true


## The chest run replayed: each pad write is one read through options_rules.gd's
## pad_frame, its events applied in order by apply_read; the chest menu that A
## opens is opened in Options as the page would. After each record the menu,
## the cast, chestOpen, the tool and the toasts written are the browser's.
func test_chest_pad_read_rule() -> bool:
	var r := route12_run("chest_rod_en")
	var a: Dictionary = r.loaded
	same([a.tool_id, a.target, a.chests, a.inventory.get("stone", 0)], ["hand", {"kind": "chest", "x": 400, "y": 304, "label": "Open storage chest"}, [{"x": 12, "y": 9, "items": {"wood": 5}}], 3],
		"the chest run loads with the hand, the chest on tile (12, 9) with 5 wood as the target, and 3 stone")
	check(a.player.x == 368 and a.player.y == 304 and not a.in_water, "Simm on the camp lake shore at (368, 304)")
	var opts := Options.new({"simm-language": "en"}, 1280.0, 720.0)
	opts.save_found = true
	var st := {"started": false, "paused": false, "death": false, "cooldown": 0.0, "menu": null, "target": "chest", "tool": "hand", "shore": true, "fishing": false, "chest_open": false}
	var tool := 0
	var now := 0.0
	var toasts: Array = []
	var seen := 0
	var record := 0
	var combos := {}
	var held_before: Array = []
	for x in r.inputs:
		if x[0] == "pad":
			now += 100.0
			var was_paused := opts.paused
			var was_started := opts.started
			opts.events.clear()
			opts.tool_is_bow = TOOLS12[tool] == "bow"
			opts.pad_frame(x[1], [0, 0, 0, 0], now)
			if was_started and not was_paused:
				var pressed: Array = x[1].filter(func(i): return not held_before.has(i)).map(func(i): return int(i))
				if pressed.size() >= 2:
					combos[str(pressed)] = opts.events.duplicate(true)
				st.started = true
				st.paused = false
				st.menu = null
				var res := Play.apply_read(opts.events, st)
				toasts.append_array(res.toasts)
				# cycleTool (game.js:344) with all six tools: the next one along.
				for e in opts.events:
					if e[0] == "cycleTool":
						tool = (tool + int(e[1]) + TOOLS12.size()) % TOOLS12.size()
				res.tool = TOOLS12[tool]
				st = res
				if st.menu == "chest" and opts.menu_kind != "chest":
					opts.open_modal("chest")
				check(st.menu == (opts.menu_kind if opts.menu_kind != "" else null), "read %d: the menu apply_read gives (%s) is the one Options shows (%s)" % [record, st.menu, opts.menu_kind])
			st.started = opts.started
			st.paused = opts.paused
			st.menu = opts.menu_kind if opts.menu_kind != "" else null
			held_before = x[1]
		elif x[0] == "record":
			var g: Dictionary = r.steps[record].game
			var label: String = r.steps[record].label
			var writes: Array = g.toast.writes.slice(seen)
			seen = g.toast.writes.size()
			var want: Array = ["Welcome back, Simm!"] if record == 0 else toasts.map(func(s): return table5().translate(s))
			same(writes, want, label + ": the toasts written")
			check(g.menu == st.menu, "%s: the menu %s (the browser %s)" % [label, st.menu, g.menu])
			check((g.fishing != null) == st.fishing, "%s: the cast is %s" % [label, "on" if st.fishing else "off"])
			check((g.chest_open != null) == st.chest_open, "%s: chestOpen is %s" % [label, "set" if st.chest_open else "not set"])
			check(g.tool_id == TOOLS12[tool] and g.paused == opts.paused, "%s: the %s in hand, paused %s" % [label, TOOLS12[tool], opts.paused])
			same([g.inventory.get("stone", 0), g.chests], [3, [{"x": 12, "y": 9, "items": {"wood": 5}}]], label + ": nothing moved between the bag and the chest")
			toasts = []
			record += 1
	check(record == r.steps.size(), "all %d records replayed" % record)
	# pad_frame's events of the two-button reads, in 0.6's order (game.js:566 to :570).
	same(combos, {
		"[0, 2]": [["interact"], ["beginAction"]],
		"[0, 7]": [["interact"], ["beginAction"]],
		"[0, 8]": [["interact"], ["openMain"], ["openModal", "bag"]],
		"[0, 3]": [["interact"], ["openModal", "build"]],
		"[0, 9]": [["interact"], ["openModal", "pause"]],
		"[2, 8]": [["beginAction"], ["openMain"], ["openModal", "bag"]],
	}, "pad_frame lists A's interact and X's beginAction before the menus it opens, and RT's beginAction after them")
	# Judged against the state after the read, A's interact in A and View would be
	# refused: chestOpen would not be set, where 0.6 sets it.
	var after := Play.apply_read(combos["[0, 8]"], {"started": true, "paused": true, "death": false, "cooldown": 0.0, "menu": "bag", "target": "chest", "tool": "rod", "shore": true, "fishing": false, "chest_open": false})
	check(not after.chest_open, "applied against the paused state after the read, A and View would leave chestOpen unset")
	return true


## Direct cases of apply_read from game.js:379 to :400 and :422, not browser runs.
func test_chest_pad_read_cases() -> bool:
	var base := {"started": true, "paused": false, "death": false, "cooldown": 0.0, "menu": null, "target": "chest", "tool": "rod", "shore": true, "fishing": false, "chest_open": false}
	var opts := Options.new({}, 1280.0, 720.0)
	opts.start()
	opts.events.clear()
	opts.pad_frame([7, 8], [0, 0, 0, 0], 100.0)
	same(opts.events, [["openMain"], ["openModal", "bag"], ["beginAction"]], "RT and View in one read: View's bag opens before RT's beginAction (game.js:567, :570)")
	var s := Play.apply_read(opts.events, base)
	check(s.menu == "bag" and not s.fishing and s.toasts.is_empty(), "so RT casts nothing and no toast is written")
	s = Play.apply_read([["beginAction"]], base.merged({"shore": false}, true))
	same(s.toasts, [Play.NO_SHORE_TOAST], "X away from water: \"Kalap\u00fc\u00fcgiks mine veekogu kaldale.\"")
	s = Play.apply_read([["beginAction"]], base.merged({"fishing": true}, true))
	check(not s.fishing and s.toasts == [Play.PACKED_TOAST], "X during a cast packs the rod")
	s = Play.apply_read([["interact"], ["beginAction"]], base.merged({"cooldown": 0.2}, true))
	check(s.menu == null and not s.chest_open and s.fishing and s.toasts == [Play.CAST_TOAST], "A and X in the cooldown after a hit: A does nothing, X casts")
	s = Play.apply_read([["interact"], ["beginAction"], ["openModal", "pause"]], base.merged({"death": true}, true))
	check(s.menu == null and not s.chest_open and not s.fishing and s.toasts.is_empty(), "while Simm is down: nothing opens and nothing casts")
	s = Play.apply_read([["interact"], ["beginAction"]], base.merged({"target": null}, true))
	check(s.notes == ["interact:<null>"] and s.fishing, "with no target A is outside these rules (0.6 jumps), and X casts")
	s = Play.apply_read([["interact"]], base.merged({"target": "resource"}, true))
	check(s.notes == ["interact:resource"] and s.menu == null and not s.chest_open, "A on a tree is outside these rules: no chest menu and chestOpen stays unset")
	s = Play.apply_read([["beginAction"]], base.merged({"tool": "axe"}, true))
	check(s.notes == ["beginAction:axe"] and not s.fishing, "with the axe X is an attack, outside these rules")
	s = Play.apply_read([["interact"]], base.merged({"fishing": true}, true))
	check(s.menu == "chest" and s.chest_open and not s.fishing and s.toasts.is_empty(), "A on the chest during a cast: the chest opens and the cast ends with no toast")
	check(Play.js_hypot(112, 96) != Play.js_hypot(144, 32) and sqrt(112.0 * 112 + 96 * 96) == sqrt(144.0 * 144 + 32 * 32), "js_hypot(112, 96) and js_hypot(144, 32) differ; the plain square roots do not")
	same([Play.js_hypot(3, 4), Play.js_hypot(0, 0), Play.js_hypot(-5, 0)], [5.0, 0.0, 5.0], "js_hypot of 3 and 4, of 0 and 0, of -5 and 0")
	return true


func test_shore_chest_ledger() -> bool:
	var parts: Array = []
	for entry in ledger.get("rows", []):
		if entry.id == "G6-66" or entry.id == "G6-77":
			for part in entry.parts:
				parts.append([entry.id, part.part, part.kind, part.get("rows", [])])
	same(parts, [["G6-66", "which tile wins a tie", "rows", ["G7-110", "G7-111"]], ["G6-77", "A on a chest with X in one pad read", "rows", ["G7-112", "G7-113"]]],
		"the ledger's G6-66 and G6-77 parts point at this slice's rows")
	var open_ids: Array = []
	for entry in ledger.get("rows", []):
		for part in entry.parts:
			if part.kind == "open":
				open_ids.append(entry.id)
	same(open_ids, ["G3-23"], "one open part is left: what \"dungeon gaps\" means")
	return true
