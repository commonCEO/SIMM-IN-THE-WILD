extends SceneTree
## GAME-005C headless tests. From gameplay/GAME-005C run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://house_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoScene := preload("res://demo/house_demo.tscn")
const DemoText := preload("res://demo/demo_text.gd")

const TESTS := [
	"test_golden_present",
	"test_tables_match_browser",
	"test_replay_all_scenarios",
	"test_probes_match_browser",
	"test_finding_build_menus_list_no_house_parts",
	"test_finding_rotation_does_nothing",
	"test_finding_defeat_keeps_build_mode",
	"test_finding_keyboard_e_uses_pad_cursor",
	"test_finding_dpad_reads_down_before_right",
	"test_finding_rest_shows_house_toast_twice",
	"test_finding_order_completes_on_first_frame_of_day",
	"test_finding_room_items_stop_bed_and_chest",
	"test_build_mode_survives_menu_ends_on_reload",
	"test_across_rest_and_reload",
	"test_house_service_orders",
	"test_house_entry_and_floors",
	"test_placement_rules",
	"test_workbench_crafting",
	"test_direct_edges",
	"test_state_is_in_memory_only",
	"test_scene_routes_match_browser",
	"test_scene_keyboard_route",
	"test_scene_pad_route",
	"test_scene_presets_and_demo_keys",
]

var _checks := 0
var _failures := 0
var _current := ""
var golden: Dictionary
var scenarios: Dictionary
var results := {}
var expanded := {}


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


## A GDScript runtime error stops a test function without raising. Every test
## returns true as its last line, so a stopped test is counted as a failure.
func _run() -> void:
	golden = _load("res://fixtures/browser_house.json")
	scenarios = _load("res://fixtures/house_scenarios.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-005C: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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
		if _failures < 60:
			printerr("  FAIL %s: %s" % [_current, what])


func near(a, b, tol := 1e-6) -> bool:
	if a == null or b == null:
		return a == b
	return absf(float(a) - float(b)) < tol


func scenario(id: String) -> Dictionary:
	for s in scenarios.scenarios:
		if s.id == id:
			return s
	return {}


func golden_result(id: String) -> Dictionary:
	for r in golden.results:
		if r.id == id:
			return r
	return {}


func run_scenario(id: String) -> Dictionary:
	if not results.has(id):
		results[id] = Runner.run(scenario(id))
	return results[id]


## Compares two values recorded by the two recorders: numbers within 1e-6,
## everything else exactly, lists and maps element by element. Returns "" when
## they match, otherwise the path to the first difference.
func diff(a, b, path := "") -> String:
	if (a is float or a is int) and (b is float or b is int):
		return "" if near(a, b) else "%s: %s != %s" % [path, a, b]
	if a is Array and b is Array:
		if a.size() != b.size():
			return "%s: %d items != %d items (%s vs %s)" % [path, a.size(), b.size(), str(a).left(300), str(b).left(300)]
		for i in a.size():
			var d := diff(a[i], b[i], "%s[%d]" % [path, i])
			if d != "":
				return d
		return ""
	if a is Dictionary and b is Dictionary:
		if a.size() != b.size():
			return "%s: keys %s != %s" % [path, a.keys(), b.keys()]
		for k in a:
			if not b.has(k):
				return "%s: missing key %s" % [path, k]
			var d := diff(a[k], b[k], "%s.%s" % [path, k])
			if d != "":
				return d
		return ""
	if typeof(a) == typeof(b) and a == b:
		return ""
	return "%s: %s != %s" % [path, str(a).left(200), str(b).left(200)]


## Frames with every "=" (same as the previous recorded frame) filled in.
static func expand(frames: Array) -> Array:
	var prev := {}
	var out := []
	for fr in frames:
		var full := {}
		for k in fr:
			if Runner.COMPACT.has(k) and fr[k] is String and fr[k] == "=":
				full[k] = prev[k]
			else:
				full[k] = fr[k]
				if Runner.COMPACT.has(k):
					prev[k] = fr[k]
		out.append(full)
	return out


## This module's replay of a scenario, expanded.
func frames_of(id: String) -> Array:
	if not expanded.has(id):
		expanded[id] = expand(run_scenario(id).frames)
	return expanded[id]


func frame_at(id: String, f: int) -> Dictionary:
	for fr in frames_of(id):
		if int(fr.f) == f:
			return fr
	return {}


func last_frame(id: String) -> Dictionary:
	var fs := frames_of(id)
	return fs[-1] if fs.size() > 0 else {}


## Events of a frame without the recorder's input lines.
func events_at(id: String, f: int) -> Array:
	var out := []
	for e in frame_at(id, f).get("ev", []):
		if not str(e).begins_with("input"):
			out.append(str(e))
	return out


## Frames whose events include `needle`.
func frames_with(id: String, needle: String) -> Array:
	var out := []
	for fr in frames_of(id):
		if fr.ev.has(needle):
			out.append(int(fr.f))
	return out


func notify(text: String) -> String:
	return "notify:" + text


func placed(type: String) -> String:
	return notify(Rules.recipe(type).name + Rules.MSG_PLACED)


func made(type: String) -> String:
	return notify(Rules.recipe(type).name + Rules.MSG_DONE)


func has_building(list: Array, type: String, x: int, y: int) -> bool:
	for b in list:
		if b[0] == type and int(b[1]) == x and int(b[2]) == y:
			return true
	return false


func res_row(fr: Dictionary, id: int) -> Array:
	for r in fr.res:
		if int(r[0]) == id:
			return r
	return []


func probe_answers(id: String) -> Array:
	for p in scenarios.probes:
		if p.id == id:
			return Runner.probe(p).answers
	return []


func answer(answers: Array, type: String, x: int, y: int):
	for a in answers:
		if a[0] == type and int(a[1]) == x and int(a[2]) == y:
			return a[3]
	return null


# ---------------------------------------------------------------- the recording

func test_golden_present() -> bool:
	check(golden.has("sources") and golden.sources.has("src/game.js") and golden.sources.has("src/model.js"), "golden has source hashes")
	check(str(golden.sources["src/game.js"]).length() == 64 and str(golden.sources["src/model.js"]).length() == 64, "hashes are sha256")
	check(golden.results.size() == scenarios.scenarios.size() and golden.results.size() == 38, "38 recorded results, one per scenario")
	check(golden.probes.size() == scenarios.probes.size() and golden.probes.size() == 11, "11 recorded placement probes")
	var names := []
	for f in golden.functions:
		names.append(f.name)
	for n in ["update", "start", "save", "readPad", "sleepUntilMorning", "updateDeath", "interact", "getTarget", "chooseTarget",
			"interiorTarget", "openModal", "renderWorkbench", "recipeBlock", "recipeOwned", "activateRecipe", "showRecipeDetail",
			"costFor", "nearBench", "canPayLocal", "missingMaterials", "houseServiceRecipe", "finishHouseOrder", "clearHomeSpace",
			"clearNPCSpace", "shorePoint", "rotateBuild", "ensureBuildCursor", "moveBuildCursor", "buildPoint", "placement", "place",
			"enterHouse", "leaveHouse", "blocked", "keydown handler", "keyup handler"]:
		check(names.has(n), "the recorder ran the browser's own " + n)
	var sha := FileAccess.get_sha256("res://fixtures/house_scenarios.json")
	check(sha == golden.scenarios_sha256, "the golden was recorded from this scenario file")
	check(golden.ids_off_page == ["startOverlay"], "only the start overlay was missing from the page model")
	return true


## The item names, the recipes with the flags this slice reads, the three house
## plans and the six people are the ones the recorder read from src/.
func test_tables_match_browser() -> bool:
	check(golden.names.size() == Rules.NAMES.size(), "37 item ids")
	for k in Rules.NAMES:
		check(golden.names.get(k, null) == Rules.NAMES[k], "name of " + k)
	check(golden.recipes.size() == Rules.RECIPES.size(), "48 recipes")
	for i in mini(golden.recipes.size(), Rules.RECIPES.size()):
		check(diff(Rules.RECIPES[i], golden.recipes[i]) == "", "recipe %d %s: %s" % [i, golden.recipes[i].id, diff(Rules.RECIPES[i], golden.recipes[i])])
	check(diff(Rules.HOUSE_PLANS, golden.house_plans) == "", "the three house plans")
	check(diff(Rules.NPCS, golden.npcs) == "", "the six people and where they stand")
	check(golden.arena.yard_tree.id == Runner.YARD_TREE.id and near(golden.arena.sea_x, Runner.TERRAIN.sea_x), "the runner's stand-in terrain is the recorder's")
	check(diff(golden.arena.pond, Runner.TERRAIN.pond) == "" and diff(golden.arena.oasis, Runner.TERRAIN.oasis) == "", "the pond and the oasis")
	return true


## Every recorded frame of every scenario, field by field.
func test_replay_all_scenarios() -> bool:
	for s in scenarios.scenarios:
		var mine: Array = run_scenario(s.id).frames
		var theirs: Array = golden_result(s.id).frames
		check(mine.size() == theirs.size(), "%s: %d frames recorded, browser %d" % [s.id, mine.size(), theirs.size()])
		var first := ""
		var bad := 0
		for i in mini(mine.size(), theirs.size()):
			var d := diff(mine[i], theirs[i], "f%s" % theirs[i].f)
			if d != "":
				bad += 1
				if first == "":
					first = d
		check(bad == 0, "%s: %d frames differ; first %s" % [s.id, bad, first])
	return true


## placement() for every type and tile the probes ask about.
func test_probes_match_browser() -> bool:
	var total := 0
	for i in scenarios.probes.size():
		var p: Dictionary = scenarios.probes[i]
		var mine := Runner.probe(p)
		check(golden.probes[i].id == p.id, "probe %d is %s" % [i, p.id])
		var d := diff(mine.answers, golden.probes[i].answers, p.id)
		check(d == "", "%s: %s" % [p.id, d])
		total += mine.answers.size()
	check(total == 6325, "6325 type and tile answers (%d)" % total)
	return true


# ---------------------------------------------------------------- findings, on this module's replays

## Finding 1: the build menus never list floor, stone floor, wall, window, door or roof,
## so a new game cannot build its own house; the house comes from Bronkings.
func test_finding_build_menus_list_no_house_parts() -> bool:
	var outdoors: Array = frame_at("build_menu_outdoors", 5).menu.cache
	check(outdoors == ["house", "fire", "chest", "garden", "bed", "table", "furnace", "deskLamp", "wallLamp", "yardLamp",
		"crystalLamp", "boat", "nest", "beacon", "frostLamp", "goldLamp"], "outdoor build list (%s)" % str(outdoors))
	var indoors: Array = frame_at("build_interior_table", 30).menu.cache
	check(indoors == ["ceiling", "stairs", "fire", "chest", "bed", "table", "furnace", "deskLamp", "wallLamp", "yardLamp",
		"crystalLamp", "frostLamp", "goldLamp"], "indoor build list (%s)" % str(indoors))
	for part in ["floor", "stoneFloor", "wall", "window", "door", "roof"]:
		check(not outdoors.has(part) and not indoors.has(part), "no %s in either list" % part)
	check(frame_at("build_menu_outdoors", 30).menu.cache == ["house"] and frame_at("build_menu_outdoors", 60).menu.cache.size() == 6,
		"PageDown: the house category holds only the service, lighting the six lamps")
	check(frame_at("build_menu_outdoors", 30).menu.filter == "house", "the second category outdoors is the house")
	return true


## Finding 2: Q, Space and pad X in build mode do nothing for every type the menus offer.
func test_finding_rotation_does_nothing() -> bool:
	check(events_at("build_fire_keyboard", 120).is_empty() and events_at("build_fire_keyboard", 130).is_empty(), "Q and Space in fire build mode: no event")
	check(frame_at("build_fire_keyboard", 130).rotation == "auto", "the rotation stays auto")
	check(events_at("build_chest_pad", 105).is_empty() and frame_at("build_chest_pad", 105).rotation == "auto", "pad X with a chest: no event")
	return true


## Finding 4: the defeat leaves build mode on; Simm is carried back to camp with it.
func test_finding_defeat_keeps_build_mode() -> bool:
	var back := frame_at("defeat_in_build_mode", 100)
	check(back.build == "fire" and back.dead != null, "build mode is still on during the defeat")
	check(near(back.p[0], 992) and near(back.p[1], 992), "Simm is back at (992, 992)")
	check(events_at("defeat_in_build_mode", 203) == [notify(Rules.MSG_MORNING)], "the morning toast ends the defeat")
	check(events_at("defeat_in_build_mode", 240) == ["sound:build", "save", placed("fire")], "E after the defeat places a fire")
	return true


## Finding 5: after the pad was used, keyboard E places at the pad cursor (input mode stays pad).
func test_finding_keyboard_e_uses_pad_cursor() -> bool:
	var fr := frame_at("pad_mode_keyboard_place", 70)
	check(fr.input == "pad" and diff(fr.cursor, [41, 33]) == "", "the pad cursor is at (41, 33) after the pad went away")
	check(events_at("pad_mode_keyboard_place", 70) == ["sound:build", "save", placed("fire")], "keyboard E places")
	check(has_building(fr.buildings, "fire", 41, 33), "the fire is on the pad cursor's tile, not 48 px along the aim")
	check(events_at("pad_mode_keyboard_place", 120) == [notify(Rules.MSG_TAKEN)], "after walking, E still aims at the same cursor tile")
	return true


## Finding 6: with D-pad right and down held only down moves; the room cursor stops at 9, 7.
func test_finding_dpad_reads_down_before_right() -> bool:
	check(diff(frame_at("build_interior_pad_clamp", 115).cursor, [6, 6]) == "", "the cursor starts at (6, 6)")
	check(diff(frame_at("build_interior_pad_clamp", 130).cursor, [6, 7]) == "", "right and down: only down")
	check(diff(frame_at("build_interior_pad_clamp", 150).cursor, [7, 7]) == "", "right alone moves right")
	check(diff(frame_at("build_interior_pad_clamp", 250).cursor, [9, 7]) == "", "held right and down stop at 9 and 7")
	check(events_at("build_interior_pad_clamp", 260) == ["sound:build", "save", placed("deskLamp")], "RT places the desk lamp at the clamp")
	check(has_building(last_frame("build_interior_pad_clamp").roomItems, "deskLamp", 9, 7), "the lamp is at (9, 7)")
	return true


## Finding 7: resting on the ready day completes the order inside the rest and shows the
## house toast twice; the morning toast is replaced.
func test_finding_rest_shows_house_toast_twice() -> bool:
	var done := notify(Rules.MSG_HOUSE_DONE)
	check(events_at("house_completes_on_rest", 5) == ["sound:build", done, "save", "save", done], "events of the rest frame")
	var fr := frame_at("house_completes_on_rest", 5)
	check(int(fr.day) == 4 and int(fr.home.level) == 1 and fr.home.order == null, "day 4, level 1, the order cleared")
	return true


## Finding 8: the order completes on the first frame of the ready day, without a visit.
func test_finding_order_completes_on_first_frame_of_day() -> bool:
	var done := notify(Rules.MSG_HOUSE_DONE)
	check(events_at("house_completes_at_midnight", 30) == ["sound:build", done, "save", notify(Rules.MSG_DAWN)], "midnight: house, save, then the dawn toast")
	var before := frame_at("house_completes_at_midnight", 24)
	check(int(before.day) == 3 and int(before.home.level) == 0, "still day 3 and no house 6 frames before")
	var fr := frame_at("house_completes_at_midnight", 30)
	check(int(fr.day) == 4 and int(fr.home.level) == 1 and int(fr.xp) == 20, "day 4, level 1, 20 XP for the night")
	check(diff(res_row(fr, 900), [900, false, true, null]) == "", "the yard tree stays gone")
	return true


## Finding 9: room items present at the first visit stop enterHouse from adding the bed and chest.
func test_finding_room_items_stop_bed_and_chest() -> bool:
	var items: Array = last_frame("stairs_with_ceilings").roomItems
	var types := {}
	for b in items:
		types[b[0]] = int(types.get(b[0], 0)) + 1
	check(types.get("ceiling", 0) == 48 and types.get("stairs", 0) == 1 and types.size() == 2, "48 ceilings and the stairs, no bed, no chest (%s)" % str(types))
	var plain: Array = last_frame("prefab_enter_leave").roomItems
	check(plain.size() == 2 and has_building(plain, "bed", 3, 3) and has_building(plain, "chest", 8, 3), "an empty room gets one bed and one chest, also after a second visit")
	return true


## Build mode survives the main menu; a reload ends it and keeps the order and the fire.
func test_build_mode_survives_menu_ends_on_reload() -> bool:
	check(events_at("menu_during_build_mode", 70) == ["openMain"], "C opens the main menu")
	check(frame_at("menu_during_build_mode", 70).build == "fire", "build mode is still on under the main menu")
	check(events_at("menu_during_build_mode", 95) == ["sound:build", "save", placed("fire")], "E after the menu places a fire")
	var after := frame_at("reload_in_build_mode", 80)
	check(events_at("reload_in_build_mode", 80) == [notify(Rules.MSG_WELCOME_BACK)], "the reload's toast")
	check(after.build == null and after.cursor == null, "the reload ends build mode")
	check(after.home.order != null and int(after.home.order.readyDay) == 4, "the order is still there")
	check(after.buildings.size() == 1 and after.buildings[0][0] == "fire", "the fire saved at frame 65 is still there")
	return true


## Codex at 8db54e0: order arrival, room identity and stairs across a rest and
## a reload, and a placement that runs out of materials.
func test_across_rest_and_reload() -> bool:
	var back := frame_at("order_arrives_after_reload", 20)
	check(events_at("order_arrives_after_reload", 20) == ["unmodeled:night monsters", notify(Rules.MSG_WELCOME_BACK)],
		"a reload at night calls spawnZombies, then the welcome toast")
	check(int(back.day) == 3 and near(back.time, 358.1, 0.02) and back.home.order != null, "the reload is back at the blur's save, order open")
	var done := Rules.MSG_HOUSE_DONE
	check(events_at("order_arrives_after_reload", 135) == ["sound:build", notify(done), "save", notify(Rules.MSG_DAWN)],
		"the house arrives on the first frame of day 4, 15 frames later than without the reload")
	var kept := frame_at("order_arrives_after_reload", 170)
	check(int(kept.day) == 4 and int(kept.home.level) == 1 and kept.home.order == null, "a reload after the arrival keeps the house")
	var rest := frame_at("house_rest_then_reload", 20)
	check(int(rest.day) == 4 and int(rest.home.level) == 1 and rest.home.order == null, "rest, then reload: day 4 and the house kept")
	var up := frame_at("room_floors_reload", 15)
	check(up.interior != null and int(up.interior.level) == 1 and diff(up.p, [192, 240]) == "", "the reload keeps Simm on floor 2")
	var down := frame_at("room_floors_reload", 30)
	check(int(down.interior.level) == 0 and diff(down.p, [192, 224]) == "", "the way out on floor 2 goes down to floor 1")
	check(events_at("room_floors_reload", 100) == ["sound:build", "save", placed("table")], "the same tile is free on floor 1")
	var tables := []
	for b in last_frame("room_floors_reload").roomItems:
		if b[0] == "table":
			tables.append([int(b[1]), int(b[2]), int(b[3].level)])
	check(tables == [[6, 5, 1], [6, 5, 0]], "two tables on tile (6, 5), one per floor, after the last reload (%s)" % str(tables))
	check(int(last_frame("room_floors_reload").interior.level) == 0, "the last reload keeps floor 1")
	check(events_at("build_runs_out", 145) == [notify(Rules.MSG_MISSING + "5 %s, 4 %s" % [Rules.NAMES.wood, Rules.NAMES.stone])],
		"the third fire lists what is missing")
	var out := last_frame("build_runs_out")
	check(out.build == "fire" and out.buildings.size() == 2 and not out.paused, "build mode survives the refusal and the menu")
	return true


# ---------------------------------------------------------------- the house service

func test_house_service_orders() -> bool:
	check(events_at("house_order_at_bronkings", 25) == ["sound:build", "save", notify(Rules.MSG_ORDERED)], "Enter at Bronkings orders the house")
	var fr := last_frame("house_order_at_bronkings")
	check(diff(fr.home, {"level": 0, "order": {"level": 1, "readyDay": 4}}) == "", "the order: level 1 on day 4")
	check(int(fr.inv.wood) == 5 and int(fr.inv.stone) == 0 and int(fr.inv.fiber) == 0, "25 wood, 15 stone, 6 fiber paid")
	check(diff(res_row(fr, 900), [900, false, true, null]) == "", "the yard tree is cleared for good")
	check(events_at("house_order_at_bronkings", 50) == [notify("%s %d" % [Rules.MSG_ORDER_READY_DAY, 4])], "a second Enter gives the ready day")
	check(events_at("house_order_plot_occupied", 25) == [notify(Rules.MSG_PLOT_TAKEN)], "a chest on the plot blocks the order")
	check(events_at("house_order_missing", 25) == [notify(Rules.MSG_MISSING + "15 %s, 15 %s" % [Rules.NAMES.wood, Rules.NAMES.stone])], "the missing list")
	check(diff(last_frame("house_upgrade_order").home, {"level": 1, "order": {"level": 2, "readyDay": 4}}) == "", "level 1 orders level 2")
	check(events_at("house_fully_upgraded", 25) == [notify(Rules.MSG_FULLY)], "level 3 is fully upgraded")
	return true


func test_house_entry_and_floors() -> bool:
	var welcome := notify(Rules.MSG_WELCOME_HOME)
	check(events_at("prefab_enter_leave", 5) == [welcome, "save"], "E at the door enters")
	var inside := frame_at("prefab_enter_leave", 5)
	check(diff(inside.p, [192, 240]) == "" and diff(inside.interior.outside, [784, 1114]) == "", "Simm at (192, 240); the way out leads to (784, 1114)")
	check(diff(frame_at("prefab_enter_leave", 30).p, [784, 1114]) == "" and frame_at("prefab_enter_leave", 30).interior == null, "E at the way out leaves")
	check(events_at("prefab_upper_floors", 100) == [notify(Rules.MSG_FLOOR_N + "2"), "save"] and events_at("prefab_upper_floors", 200) == [notify(Rules.MSG_FLOOR_N + "3"), "save"], "floors 2 and 3")
	check(int(frame_at("prefab_upper_floors", 220).interior.level) == 1 and int(frame_at("prefab_upper_floors", 250).interior.level) == 0, "the way out goes down one floor")
	check(frame_at("prefab_upper_floors", 280).interior == null, "on floor 1 it leaves")
	check(events_at("stairs_need_ceilings", 150) == [notify(Rules.MSG_NEED_CEILINGS)], "stairs without the 48 ceilings are refused")
	check(events_at("stairs_with_ceilings", 150) == [notify(Rules.MSG_FLOOR_N + "2"), "save"], "with them the stairs lead up")
	check(events_at("stairs_with_ceilings", 100) == ["sound:build", "save", placed("stairs")], "stairs placed for 8 wood")
	return true


# ---------------------------------------------------------------- placement

func test_placement_rules() -> bool:
	var open := probe_answers("open_ground")
	for t in ["chest", "bed", "table"]:
		check(answer(open, t, 37, 33) == Rules.MSG_ON_SIMM, "%s on Simm's tile is refused" % t)
	for t in ["fire", "furnace", "garden", "beacon", "nest", "deskLamp", "wallLamp", "yardLamp", "crystalLamp", "frostLamp", "goldLamp"]:
		check(answer(open, t, 37, 33) == "", "%s on Simm's tile is allowed (no body)" % t)
	for t in ["wall", "door", "window", "roof"]:
		check(answer(open, t, 37, 33) == Rules.MSG_FLOOR_FIRST, "%s needs a floor" % t)
	var room := probe_answers("room")
	check(answer(room, "goldLamp", 5, 5) == "" and answer(room, "frostLamp", 5, 5) == "", "the frost and gold lamps fit indoors")
	check(answer(room, "garden", 5, 5) == Rules.MSG_OUTDOOR_ONLY and answer(room, "boat", 5, 5) == Rules.MSG_OUTDOOR_ONLY, "garden and boat only outdoors")
	check(answer(room, "fire", 1, 7) == Rules.MSG_ROOM_AREA and answer(room, "fire", 10, 7) == Rules.MSG_ROOM_AREA, "columns 1 and 10 are outside the room's area")
	check(answer(room, "fire", 2, 7) == "" and answer(room, "fire", 9, 7) == "", "columns 2 and 9 are inside it")
	check(answer(probe_answers("in_cave"), "fire", 37, 33) == Rules.MSG_CAVE, "nothing in a cave")
	var garden := last_frame("build_garden_berries")
	check(diff(res_row(garden, 502), [502, false, false, 360.333333333]) == "", "a garden over berry bush 502 kills it until age + 360")
	check(events_at("build_refused_tree", 40) == [notify(Rules.MSG_TREE)], "a chest on the tree is refused")
	check(events_at("build_beacon", 65) == ["sound:crystal", notify(Rules.MSG_BEACON), "sound:build", "save", placed("beacon")], "the beacon's own toast first")
	check(last_frame("build_beacon").beacon == true, "beaconBuilt")
	check(events_at("build_too_far_pad", 110) == [notify(Rules.MSG_FAR)], "5 tiles right of the first tile is too far")
	check(events_at("build_on_simm_pad", 70) == [notify(Rules.MSG_ON_SIMM)] and events_at("build_on_simm_pad", 170) == ["sound:build", "save", placed("deskLamp")],
		"the pad cursor on Simm: chest refused, desk lamp placed")
	var w := Runner.make_world({"player": [1200, 1060], "inventory": {"wood": 20}})
	w.build_type = "fire"
	var at := Rules.placement(w, 1200 + 144.0, 1060)
	check(int(at.gx) == 42 and at.reason == Rules.MSG_FAR, "the tile centre (1360, 1072) is 160 px away: too far")
	return true


# ---------------------------------------------------------------- the workbench

func test_workbench_crafting() -> bool:
	check(events_at("craft_tools_keyboard", 20) == ["sound:craft", "save", made("pickaxe")], "the pickaxe")
	check(events_at("craft_tools_keyboard", 40) == [notify(Rules.MSG_OWNED)], "Enter on an owned tool")
	var tools := last_frame("craft_tools_keyboard")
	check(tools.tools == ["hand", "axe", "pickaxe", "torch", "bow"] and int(tools.xp) == 24, "three tools, 8 XP each")
	check(events_at("craft_away_from_bench", 70) == [notify(Rules.MSG_SHORE)], "water away from the shore")
	check(int(last_frame("craft_water_shore").inv.water) == 2, "two bottles at the pond")
	var gear := last_frame("craft_gear_pad")
	check(diff(gear.gear, {"axe": true, "charm": true}) == "" and int(gear.maxhp) == 6 and int(gear.hp) == 6, "the charm: max hearts 5 to 6, the hearts with it")
	check(events_at("craft_gear_pad", 240) == [notify(Rules.MSG_BASE_TOOL)], "the bone bow needs the base bow")
	check(int(last_frame("craft_bag_upgrades").bag) == 40 and events_at("craft_bag_upgrades", 120) == [notify(Rules.MSG_OWNED)], "four bags to 40 slots, then owned")
	check(int(last_frame("craft_skill_discount").bag) == 25, "craft 2: the bag costs 10 fiber and 2 herbs")
	check(events_at("craft_full_bag", 50) == [notify(Rules.MSG_BAG_FULL)] and events_at("craft_full_bag", 90) == ["sound:craft", "save", made("fiber")], "a full bag refuses the potion, takes fiber")
	var chest := last_frame("craft_chest_materials")
	check(chest.tools.has("torch") and int(chest.inv.wood) == 0, "the torch takes wood from the bag and the chest")
	check(diff(chest.buildings[0][3].items, {"wood": 4, "fiber": 1}) == "", "the chest gives 1 wood and 1 fiber")
	return true


# ---------------------------------------------------------------- direct calls

## Module calls the recordings do not reach.
func test_direct_edges() -> bool:
	var st := Rules.fresh_state()
	check(not Rules.prefab_blocked(st, 750.0, 1000.0), "no house, nothing blocks")
	st.home.level = 1
	check(not Rules.prefab_blocked(st, 704.0, 1000.0) and Rules.prefab_blocked(st, 704.5, 1000.0), "west edge: x 704 is outside, 704.5 inside")
	check(not Rules.prefab_blocked(st, 864.0, 1000.0) and Rules.prefab_blocked(st, 863.5, 1000.0), "east edge: x 864 is outside")
	check(not Rules.prefab_blocked(st, 750.0, 960.0) and Rules.prefab_blocked(st, 750.0, 960.5), "north edge: y 960 is outside")
	check(not Rules.prefab_blocked(st, 750.0, 1068.8) and Rules.prefab_blocked(st, 750.0, 1068.7), "south edge: y 1068.8 is outside")
	var exit := Rules.house_exit_point(Rules.prefab_house(st))
	check(near(exit.x, 784) and near(exit.y, 1114), "the way out is 42 px below the door")
	st.skills.craft = 3
	var service := Rules.house_service_recipe(st)
	check(diff(Rules.cost_for(st, service), {"wood": 45, "slab": 12, "iron": 4}) == "", "the service cost ignores the craft skill")
	check(diff(Rules.cost_for(st, Rules.recipe("bow")), {"wood": 5, "fiber": 3}) == "", "craft 3 on the bow: 6 wood to 5, 3 fiber stays 3")
	check(diff(Rules.cost_for(st, Rules.recipe("torch")), {"wood": 2, "fiber": 1}) == "", "never below 1")
	st.home = {"level": 3, "x": 24, "y": 33, "order": null}
	check(Rules.house_service_recipe(st).name == Rules.HOUSE_PLANS[2].name and not Rules.order_house(st), "level 3: the last plan is shown and the order refused")
	st.home = {"level": 0, "x": 24, "y": 33, "order": {"level": 1, "readyDay": 4}}
	st.day = 3
	check(not Rules.complete_house(st) and int(st.home.level) == 0, "day 3 does not complete a day 4 order")
	check(not Rules.order_house(st), "a second order is refused")
	st.day = 9
	check(Rules.complete_house(st) and int(st.home.level) == 1 and st.home.order == null, "any day from the ready day completes it")
	var plot := Rules.fresh_state()
	plot.inventory.wood = 25
	plot.inventory.stone = 15
	plot.inventory.fiber = 6
	plot.buildings.append({"type": "chest", "x": 26, "y": 34, "items": {}})
	check(not Rules.order_house(plot) and plot.inventory.wood == 25, "orderHouse itself refuses an occupied plot (tile 26, 34 is its corner)")
	plot.buildings[0].x = 27
	check(Rules.order_house(plot) and plot.inventory.wood == 0 and int(plot.home.order.readyDay) == 4, "one tile further east the order is taken")
	check(Rules.home_state({"inventory": {}}).level == 0, "a save without a home gets level 0 at (24, 33)")
	var w := Runner.make_world({"player": [1200, 1060]})
	Rules.key_down(w, "KeyE", true)
	check(w.keys.is_empty() and w.log.is_empty(), "a key repeat is ignored")
	check(Rules.placement(w, 1200, 1060).reason == Rules.MSG_PICK, "no build type: choose a part")
	w.build_type = "wall"
	Rules.rotate_build(w)
	check(w.rotation == "v" and w.log[-1] == notify(Rules.MSG_WALL_V), "a wall would rotate (no menu offers one)")
	Rules.rotate_build(w)
	check(w.rotation == "h" and w.log[-1] == notify(Rules.MSG_WALL_H), "and back")
	w.build_type = "fire"
	w.rotation = "auto"
	w.log.clear()
	Rules.rotate_build(w)
	check(w.rotation == "auto" and w.log.is_empty(), "a fire does not rotate")
	w.build_cursor = {"x": 188, "y": 140}
	Rules.move_build_cursor(w, 5, 5)
	check(int(w.build_cursor.x) == Rules.W - 3 and int(w.build_cursor.y) == Rules.H - 3 and w.input_mode == "pad", "outdoors the cursor stops 3 tiles from the edge")
	w.build_cursor = {"x": 3, "y": 3}
	Rules.move_build_cursor(w, -5, -5)
	check(int(w.build_cursor.x) == 2 and int(w.build_cursor.y) == 2, "and at 2 on the low side")
	check(not Rules.can_ascend(w.state), "no stairs outdoors")
	w.log.clear()
	Rules.open_menu(w, "garden")
	check(not w.modal_open and w.log == ["unmodeled:menu garden"], "menus outside this slice are logged, not opened")
	w.death = {"time": 0.0, "restored": false}
	Rules.open_menu(w, "build")
	check(not w.modal_open, "no menu opens during the defeat")
	w.death = null
	Rules.change_filter(w, 1)
	check(w.filters.build == "all" and not w.modal_open, "a category change with no menu open does nothing")
	check(Rules.max_health({"skills": {"combat": 1}, "gear": {"charm": true}}) == 7, "max hearts: 5 + combat + 1 with the charm")
	var full := Rules.fresh_state()
	full.inventory.stone = 400
	check(not Rules.add_item(full, "wood", 1) and full.inventory.wood == 0, "a full bag refuses a new stack")
	check(not Rules.add_item(full, "nothing", 1) and not Rules.add_item(full, "wood", -1), "unknown ids and negative amounts are refused")
	return true


## Nothing in the module reads files, the clock, the scene tree or the OS; two worlds share
## nothing; a run leaves the tables as they were.
func test_state_is_in_memory_only() -> bool:
	var f := FileAccess.open("res://house_rules.gd", FileAccess.READ)
	var src := f.get_as_text() if f != null else ""
	check(src.length() > 50000, "the module was read")
	for word in ["FileAccess", "Time.", "OS.", "Engine.", "get_tree", "Input.", "ResourceSaver", "DirAccess", "randf", "randi"]:
		check(not src.contains(word), "the module does not use " + word)
	var high := 0
	for b in src.to_utf8_buffer():
		if b > 127:
			high += 1
	check(high == 0, "the module is plain ASCII (%d high bytes)" % high)
	var setup: Dictionary = scenario("craft_chest_materials").setup
	var a := Runner.make_world(setup)
	var b := Runner.make_world(setup)
	a.state.inventory.wood = 99
	a.state.buildings[0].items.wood = 77
	a.state.home.level = 3
	check(b.state.inventory.wood == 1 and b.state.buildings[0].items.wood == 5 and b.state.home.level == 0, "two worlds from one setup share nothing")
	check(Rules.HOUSE_PLANS[0].cost.wood == 25 and Rules.recipe("torch").cost.wood == 2 and Rules.NPCS[1].id == "miner", "the tables are unchanged after the runs")
	Rules.save(a)
	check(a.stored is String and str(a.stored).contains("\"wood\":99") and b.stored == null, "save writes to the world's own memory only")
	return true


# ---------------------------------------------------------------- the demo scene

const CODE_TO_KEY := {
	"KeyE": KEY_E, "KeyW": KEY_W, "KeyA": KEY_A, "KeyS": KEY_S, "KeyD": KEY_D, "KeyB": KEY_B, "KeyQ": KEY_Q, "KeyC": KEY_C,
	"ArrowDown": KEY_DOWN, "ArrowUp": KEY_UP, "Enter": KEY_ENTER, "Space": KEY_SPACE, "Escape": KEY_ESCAPE,
	"PageUp": KEY_PAGEUP, "PageDown": KEY_PAGEDOWN,
}
const STD_TO_GODOT := {0: JOY_BUTTON_A, 1: JOY_BUTTON_B, 2: JOY_BUTTON_X, 3: JOY_BUTTON_Y, 4: JOY_BUTTON_LEFT_SHOULDER,
	5: JOY_BUTTON_RIGHT_SHOULDER, 8: JOY_BUTTON_BACK, 9: JOY_BUTTON_START, 12: JOY_BUTTON_DPAD_UP, 13: JOY_BUTTON_DPAD_DOWN,
	14: JOY_BUTTON_DPAD_LEFT, 15: JOY_BUTTON_DPAD_RIGHT}
const STD_TRIGGERS := {6: JOY_AXIS_TRIGGER_LEFT, 7: JOY_AXIS_TRIGGER_RIGHT}


func _scene() -> Node:
	var s: Node = DemoScene.instantiate()
	root.add_child(s)
	s.auto_frames = false
	return s


func key_event(code: int, pressed: bool, echo := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.keycode = code
	e.pressed = pressed
	e.echo = echo
	return e


func button_event(b: int, pressed: bool) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = pressed
	return e


func motion_event(axis: int, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	return e


func press(s: Node, code: int) -> void:
	check(s.handle_event(key_event(code, true)), "the demo takes key %s" % OS.get_keycode_string(code))
	s.handle_event(key_event(code, false))


func step(s: Node, frames := 1) -> void:
	for i in frames:
		s.tick(1.0 / 60.0)


func tap(s: Node, b: int, frames := 2) -> void:
	s.handle_event(button_event(b, true))
	step(s, frames)
	s.handle_event(button_event(b, false))
	step(s)


func pull(s: Node, axis: int, frames := 2) -> void:
	s.handle_event(motion_event(axis, 1.0))
	step(s, frames)
	s.handle_event(motion_event(axis, 0.0))
	step(s)


## Turns one scenario event into the Godot events a player would cause. `pad` holds the
## previous pad state so only changes become events, as a real device sends them.
func godot_events(ev: Dictionary, pad: Dictionary) -> Array:
	var out := []
	match ev.do:
		"keydown":
			out.append(key_event(CODE_TO_KEY[ev.code], true, bool(ev.get("repeat", false))))
		"keyup":
			out.append(key_event(CODE_TO_KEY[ev.code], false))
		"reload":
			out.append(key_event(KEY_F9, true))
			out.append(key_event(KEY_F9, false))
		"hurt":
			out.append(key_event(KEY_F10, true))
			out.append(key_event(KEY_F10, false))
		"open":
			if str(ev.get("kind", "")) == "craft":
				out.append(key_event(KEY_F11, true))
				out.append(key_event(KEY_F11, false))
			else:
				out.append(null)
		"blur":
			out.append("focus_out")
		"nopad":
			out.append("pad_gone")
			pad.buttons = []
			pad.axes = [0.0, 0.0, 0.0, 0.0]
		"pad":
			var now := []
			for b in ev.get("buttons", []):
				now.append(int(b))
			for b in pad.buttons:
				if not now.has(b):
					out.append(motion_event(STD_TRIGGERS[b], 0.0) if STD_TRIGGERS.has(b) else button_event(STD_TO_GODOT[b], false))
			for b in now:
				if not pad.buttons.has(b):
					out.append(motion_event(STD_TRIGGERS[b], 1.0) if STD_TRIGGERS.has(b) else button_event(STD_TO_GODOT[b], true))
			var axes: Array = ev.get("axes", [0, 0, 0, 0])
			for i in 4:
				if float(axes[i]) != float(pad.axes[i]):
					out.append(motion_event([JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y][i], float(axes[i])))
			pad.buttons = now
			pad.axes = [float(axes[0]), float(axes[1]), float(axes[2]), float(axes[3])]
		_:
			out.append(null)
	return out


func feed(s: Node, e) -> void:
	if e is String and e == "focus_out":
		s.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	elif e is String and e == "pad_gone":
		s.joy_connection(false)
	elif e is InputEvent:
		check(s.handle_event(e), "the demo takes %s" % e.as_text())


## Every scenario again, this time through the demo's own input handling: Godot key, pad
## button, trigger and stick events, the pad going away, F9 for the reload, F10 for the hit
## and F11 for the craft tab. Each recorded browser frame is compared with the demo's world.
func test_scene_routes_match_browser() -> bool:
	var compared := 0
	for sc in scenarios.scenarios:
		var id: String = sc.id
		var gframes := {}
		for x in expand(golden_result(id).frames):
			gframes[int(x.f)] = x
		var s := _scene()
		s.load_setup(sc.setup)
		var by_frame := {}
		for e in sc.get("events", []):
			if not by_frame.has(int(e.f)):
				by_frame[int(e.f)] = []
			by_frame[int(e.f)].append(e)
		var pad := {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}
		var dt := 1.0 / float(sc.get("fps", 60))
		var bad := ""
		for f in int(sc.frames):
			for e in by_frame.get(f, []):
				for ge in godot_events(e, pad):
					check(ge != null, "%s: event %s has a Godot route" % [id, str(e.do)])
					if ge != null:
						feed(s, ge)
			s.tick(dt, f * dt * 1000.0)
			if gframes.has(f):
				var mine := Runner.snapshot(s.w, f, s.last_events)
				var gx: Dictionary = gframes[f]
				var want := []
				for x in gx.ev:
					if not str(x).begins_with("input"):
						want.append(x)
				var d := diff(mine.ev, want, "f%d.ev" % f)
				for k in gx:
					if k != "ev" and d == "":
						d = diff(mine[k], gx[k], "f%d.%s" % [f, k])
				if d != "" and bad == "":
					bad = d
				compared += 1
		check(bad == "", "%s through the demo's input (%s)" % [id, bad])
		s.queue_free()
	var total := 0
	for r in golden.results:
		total += r.frames.size()
	check(compared == total, "frames compared through the demo: %d of %d" % [compared, total])
	print("    scene routes: %d scenarios, %d recorded frames compared" % [scenarios.scenarios.size(), compared])
	return true


func test_scene_keyboard_route() -> bool:
	var s := _scene()
	check(s.preset == 0 and near(s.w.state.player.x, 1027), "the demo opens at the camp bench")
	press(s, KEY_E)
	step(s)
	check(s.w.modal_open and s.w.menu_kind == "craft", "E at the bench opens the craft menu")
	press(s, KEY_PAGEDOWN)
	check(s.w.filters.craft == "tools", "PageDown: the tools category")
	var pick: String = s.focused()
	check(pick == "axe" or pick == "pickaxe", "the focus is on the first ready tool (%s)" % pick)
	var tool: String = pick
	press(s, KEY_ENTER)
	step(s)
	check(s.w.state.tools.has(tool) and s.toast == Rules.recipe(tool).name + Rules.MSG_DONE, "Enter crafts the %s" % tool)
	check(DemoText.toast_english(s.toast) == "%s is ready!" % Rules.recipe(tool).name, "the toast's English line")
	press(s, KEY_PAGEUP)
	press(s, KEY_ESCAPE)
	step(s)
	check(not s.w.modal_open and not s.w.paused and s.w.filters.craft == "all", "PageUp back to all, Esc closes")
	press(s, KEY_F6)
	press(s, KEY_B)
	step(s)
	check(s.w.menu_kind == "build" and s.focused() == "fire", "B away from Bronkings opens the build menu on the fire")
	press(s, KEY_ENTER)
	step(s)
	check(s.w.build_type == "fire" and not s.w.modal_open and s.toast == Rules.MSG_BUILD_HELP, "Enter starts build mode")
	var preview: Dictionary = s.build_preview()
	check(preview.valid and int(preview.gx) == 39 and int(preview.gy) == 33, "the preview tile is 48 px along the aim: (39, 33)")
	press(s, KEY_E)
	step(s)
	check(s.toast == Rules.recipe("fire").name + Rules.MSG_PLACED and s.w.state.buildings.size() == 1, "E places the fire")
	check(not s.build_preview().valid and s.build_preview().reason == Rules.MSG_TAKEN, "the preview now says the tile is taken")
	press(s, KEY_Q)
	step(s)
	check(s.last_events.is_empty() and s.w.rotation == "auto", "Q does nothing for a fire")
	press(s, KEY_ESCAPE)
	step(s)
	check(s.w.build_type == null, "Esc ends build mode")
	check(not s.handle_event(key_event(KEY_Z, true)), "an unmapped key is left alone")
	s.handle_event(key_event(KEY_B, true, true))
	step(s)
	check(not s.w.modal_open, "a held key's echo does not act (game.js:525 skips e.repeat)")
	s.queue_free()
	return true


func test_scene_pad_route() -> bool:
	var s := _scene()
	press(s, KEY_F6)
	check(s.pad_state() == null, "no pad until the first pad event")
	tap(s, JOY_BUTTON_Y)
	check(s.w.menu_kind == "build" and s.pad_state() != null, "Y opens the build menu")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.2))
	step(s)
	check(s.w.filters.build == "all", "RT at 0.2 is not down")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.3))
	step(s)
	check(s.w.filters.build == "house", "RT past 0.25 changes the category")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	step(s)
	pull(s, JOY_AXIS_TRIGGER_LEFT)
	check(s.w.filters.build == "all" and s.focused() == "fire", "LT goes back")
	tap(s, JOY_BUTTON_A)
	check(s.w.build_type == "fire" and diff(s.w.build_cursor, {"x": 39, "y": 33}) == "", "A starts build mode with the cursor at (39, 33)")
	tap(s, JOY_BUTTON_DPAD_RIGHT)
	check(int(s.w.build_cursor.x) == 40, "the D-pad moves the tile")
	tap(s, JOY_BUTTON_A)
	check(s.w.state.buildings.size() == 1 and int(s.w.state.buildings[0].x) == 40, "A places the fire at (40, 33)")
	tap(s, JOY_BUTTON_X)
	check(s.w.rotation == "auto" and s.last_events.is_empty(), "X does nothing for a fire")
	s.handle_event(motion_event(JOY_AXIS_RIGHT_Y, 0.9))
	step(s)
	s.handle_event(motion_event(JOY_AXIS_RIGHT_Y, 0.0))
	step(s)
	check(int(s.w.build_cursor.y) == 34, "the right stick moves the tile down")
	pull(s, JOY_AXIS_TRIGGER_RIGHT)
	check(s.w.state.buildings.size() == 2, "RT places a second fire")
	tap(s, JOY_BUTTON_B)
	check(s.w.build_type == null, "B ends build mode")
	var y0: float = s.w.state.player.y
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 1.0))
	step(s, 60)
	check(near(s.w.state.player.y - y0, 105.0, 1e-6), "the left stick walks 105 px in 1 s")
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 0.0))
	step(s)
	press(s, KEY_F8)
	tap(s, JOY_BUTTON_A)
	check(s.w.menu_kind == "craft", "A at the bench opens the craft menu")
	tap(s, JOY_BUTTON_START)
	check(not s.w.modal_open, "Menu closes")
	s.joy_connection(false)
	check(s.pad_state() == null, "a pad going away leaves no pad")
	s.queue_free()
	return true


func test_scene_presets_and_demo_keys() -> bool:
	var s := _scene()
	var targets := ["bench", "resource", "campRest", "prefab", null, "houseExit", "bench"]
	for i in s.PRESET_KEYS.size():
		press(s, s.PRESET_KEYS[i])
		check(s.preset == i, "%s loads preset %d" % [s.preset_key_name(i), i + 1])
		var want: Array = s.PRESET_SETUPS[i].player
		check(near(s.w.state.player.x, want[0]) and near(s.w.state.player.y, want[1]), "preset %d puts Simm at %s" % [i + 1, str(want)])
		step(s)
		var t = Rules.get_target(s.w)
		var kind = null if t == null else str(t.kind)
		check(kind == targets[i], "preset %d target %s (%s)" % [i + 1, str(targets[i]), str(kind)])
	check(s.preset_key_name(4) == "F6" and s.preset_key_name(3) == "F4", "F5 is skipped: it saves")
	press(s, KEY_F2)
	check(Vector2(1070, 960).distance_to(Vector2(Rules.NPCS[1].x, Rules.NPCS[1].y)) < Rules.BRONKINGS_REACH, "F2 is within Bronkings' 65 px service reach (not the 44 px talk reach)")
	press(s, KEY_F3)
	step(s, 310)
	check(int(s.w.state.home.level) == 1 and int(s.w.state.day) == 4 and s.log_lines.has(notify(Rules.MSG_HOUSE_DONE)), "F3: the house is done at midnight")
	press(s, KEY_F4)
	press(s, KEY_E)
	step(s)
	check(s.w.state.interior != null and s.toast == Rules.MSG_WELCOME_HOME, "F4: E at the door enters the home")
	var stairs := 0
	for b in s.w.state.roomItems:
		if b.type == "stairs":
			stairs += 1
	check(stairs == 2, "a level 3 home has stairs on floors 1 and 2")
	press(s, KEY_F7)
	press(s, KEY_B)
	step(s)
	check(s.w.menu_kind == "build" and Rules.menu_info(s.w).cache[0] == "ceiling", "F7: the indoor build list starts with the ceiling")
	press(s, KEY_ESCAPE)
	step(s)
	press(s, KEY_F1)
	press(s, KEY_F9)
	check(s.log_lines[-1] == "demo: nothing saved yet", "F9 with no save does nothing")
	var start: float = s.w.state.worldAge
	press(s, KEY_F12)
	check(near(s.w.state.worldAge, start + 60.0, 1e-6), "F12 plays 60 s")
	press(s, KEY_F5)
	var age: float = s.w.state.worldAge
	step(s, 30)
	press(s, KEY_F9)
	step(s)
	check(near(s.w.state.worldAge, age + 1.0 / 60.0, 1e-6) and s.toast == Rules.MSG_WELCOME_BACK, "F9 loads the F5 save and the 30 frames after it are gone")
	press(s, KEY_F6)
	press(s, KEY_F11)
	step(s)
	check(s.w.menu_kind == "craft" and Rules.menu_info(s.w).cache.size() > 0, "F11 opens the craft tab away from the bench")
	var ready := []
	var torch := ""
	for row in Rules.view(s.w):
		if row[0] == "r" and row[5] == "true":
			ready.append(row[1])
		if row[0] == "r" and row[1] == "torch":
			torch = row[5]
	var hand_only := true
	for k in ready:
		if not Rules.recipe(str(k)).get("hand", false):
			hand_only = false
	check(hand_only and torch == "false", "away from the bench only hand recipes are ready; the torch is not, with wood and fibre in the bag")
	press(s, KEY_ESCAPE)
	press(s, KEY_B)
	step(s)
	press(s, KEY_ENTER)
	step(s)
	press(s, KEY_F10)
	step(s)
	check(s.w.death != null and s.w.build_type == "fire", "F10 is the hit that ends in the defeat; build mode stays on")
	step(s, 170)
	check(s.w.death == null and s.toast == Rules.MSG_MORNING and near(s.w.state.player.x, 992), "the morning after it, back at camp")
	press(s, KEY_F5)
	s.w.log.clear()
	s.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(s.w.log.has("save"), "focus loss saves, as the window blur does")
	var texts := []
	for k in DemoText.TOAST_EN:
		texts.append(DemoText.TOAST_EN[k])
	for p in DemoText.PRESETS:
		texts.append(p[0])
		texts.append(p[1])
	texts.append_array(DemoText.HELP)
	var dashes := 0
	for t in texts:
		if str(t).contains(char(0x2014)) or str(t).contains(char(0x2013)):
			dashes += 1
	check(dashes == 0, "no long dashes in the demo's own text")
	check(DemoText.PRESETS.size() == s.PRESET_SETUPS.size() and s.PRESET_KEYS.size() == s.PRESET_SETUPS.size(), "one name and one key per preset")
	check(DemoText.toast_english(Rules.MSG_MISSING + "15 %s, 15 %s" % [Rules.NAMES.wood, Rules.NAMES.stone]) == "Missing: 15 wood, 15 stone", "the missing list in English")
	check(DemoText.toast_english("%s %d" % [Rules.MSG_ORDER_READY_DAY, 4]) == "The house is ready on day 4", "the ready day in English")
	check(DemoText.toast_english(Rules.MSG_FLOOR_N + "2") == "FLOOR 2", "the floor toast in English")
	for k in Rules.MENU_TEXT:
		check(Rules.MENU_TEXT[k].size() == 2, "menu text for " + str(k))
	s.queue_free()
	return true
