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


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	golden = _load("res://fixtures/browser_saves.json")
	route = _load("res://fixtures/title_route.json")
	terrain = RealTerrain.new()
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
