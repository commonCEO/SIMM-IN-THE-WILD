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
var f64_numbers := 0
var f64_inexact := 0
var f64_module_misreads := 0
var f64_missing := 0


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	golden = _load("res://fixtures/browser_saves.json")
	route = _load("res://fixtures/title_route.json")
	terrain = RealTerrain.new()
	golden2 = _load_exact("res://fixtures/browser_options.json")
	route2 = _load_exact("res://fixtures/options_route.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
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
