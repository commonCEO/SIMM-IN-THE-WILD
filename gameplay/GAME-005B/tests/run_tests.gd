extends SceneTree
## GAME-005B headless tests. From gameplay/GAME-005B run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://production_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const DemoScene := preload("res://demo/production_demo.tscn")
const DemoText := preload("res://demo/demo_text.gd")

const TESTS := [
	"test_golden_present",
	"test_tables_match_browser",
	"test_replay_all_scenarios",
	"test_finding_menu_freezes_both_clocks",
	"test_finding_rest_grows_crops_not_fuel",
	"test_finding_defeat_keeps_world_age",
	"test_finding_room_stations_never_burn",
	"test_finding_reload_returns_to_last_save",
	"test_finding_harvest_all_or_nothing",
	"test_finding_tools_filter_drops_fuel_button",
	"test_finding_unripe_bed_a_closes",
	"test_finding_double_a_replants_carrot",
	"test_finding_low_fuel_cooks_to_zero",
	"test_cooking_and_smelting_routes",
	"test_menu_focus_and_repeat",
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


func _initialize() -> void:
	process_frame.connect(_run, CONNECT_ONE_SHOT)


## A GDScript runtime error stops a test function without raising. Every test
## returns true as its last line, so a stopped test is counted as a failure.
func _run() -> void:
	golden = _load("res://fixtures/browser_production.json")
	scenarios = _load("res://fixtures/production_scenarios.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-005B: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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


func test_golden_present() -> bool:
	check(golden.has("sources") and golden.sources.has("src/game.js") and golden.sources.has("src/model.js"), "golden has source hashes")
	check(str(golden.sources["src/game.js"]).length() == 64 and str(golden.sources["src/model.js"]).length() == 64, "hashes are sha256")
	check(golden.results.size() == scenarios.scenarios.size() and golden.results.size() == 25, "25 recorded results, one per scenario")
	var names := []
	for f in golden.functions:
		names.append(f.name)
	for n in ["update", "openModal", "renderWorkbench", "recipeBlock", "activateRecipe", "showRecipeDetail", "cacheMenu", "focusMenu",
			"moveMenu", "activateMenu", "extraMenu", "gardenDescription", "nearStation", "readPad", "sleepUntilMorning", "updateDeath",
			"interact", "getTarget", "interiorTarget", "save", "start"]:
		check(names.has(n), "the recorder ran the browser's own " + n)
	var sha := FileAccess.get_sha256("res://fixtures/production_scenarios.json")
	check(sha == golden.scenarios_sha256, "the golden was recorded from this scenario file")
	check(golden.ids_off_page == ["recipeList", "startOverlay"], "only the two expected page ids were missing from the page model")
	return true


## The item names, the eight cook and smelt recipes and the five crops are the
## ones the recorder read from src/model.js.
func test_tables_match_browser() -> bool:
	for k in Rules.ITEMS:
		check(golden.names.get(k, null) == Rules.NAMES[k], "name of " + k)
	check(golden.names.size() == Rules.ITEMS.size(), "21 item ids")
	check(golden.recipes.size() == Rules.RECIPES.size(), "8 cook and smelt recipes")
	for i in mini(golden.recipes.size(), Rules.RECIPES.size()):
		var g: Dictionary = golden.recipes[i]
		var r: Dictionary = Rules.RECIPES[i]
		check(g.id == r.id and g.name == r.name, "recipe %d is %s" % [i, g.id])
		check(diff(g.cost, r.cost) == "", "cost of " + g.id)
		check(bool(g.cook) == r.get("cook", false) and bool(g.smelt) == r.get("smelt", false), "station of " + g.id)
	check(golden.crops.keys() == Rules.CROPS.keys(), "the five crops in source order")
	for id in golden.crops:
		var g: Dictionary = golden.crops[id]
		var c: Dictionary = Rules.CROPS.get(id, {})
		check(g.name == c.get("name") and near(g.duration, c.get("duration")) and near(g["yield"], c.get("yield")), "crop " + id)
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


# ---------------------------------------------------------------- helpers over this module's replays

func frame_at(id: String, f: int) -> Dictionary:
	for fr in run_scenario(id).frames:
		if int(fr.f) == f:
			return fr
	return {}


## Frames of a replayed scenario (this module's run) whose events include `needle`.
func frames_with(id: String, needle: String) -> Array:
	var out := []
	for fr in run_scenario(id).frames:
		for e in fr.ev:
			if str(e) == needle:
				out.append(int(fr.f))
				break
	return out


func fuel_of(fr: Dictionary, scene := "out") -> float:
	for st in fr.stations:
		if st[0] == scene and (st[1] == "fire" or st[1] == "furnace"):
			return float(st[4])
	return -1.0


func chest_of(fr: Dictionary) -> Dictionary:
	for st in fr.stations:
		if st[1] == "chest":
			return st[4]
	return {}


func notify(text: String) -> String:
	return "notify:" + text


func view_has(fr: Dictionary, row: Array) -> bool:
	if fr.view == null:
		return false
	for r in fr.view:
		if diff(r, row) == "":
			return true
	return false


func view_has_key(fr: Dictionary, kind: String, key: String) -> bool:
	if fr.view == null:
		return false
	for r in fr.view:
		if r[0] == kind and str(r[1]) == key:
			return true
	return false


# ---------------------------------------------------------------- browser findings (README)

## An open menu stops the world: game.js:882 runs update only while not paused, so the
## crop clock (worldAge) and the fuel stand still for the 30 s the garden menu is open.
func test_finding_menu_freezes_both_clocks() -> bool:
	var at10 := frame_at("menu_open_freezes", 10)
	var at1800 := frame_at("menu_open_freezes", 1800)
	check(at10.paused and at1800.paused and at1800.menu.kind == "garden", "the garden menu is open from frame 10 to 1800")
	check(near(at10.age, at1800.age) and near(at1800.age, 1.0 / 6.0), "world age stays at %s for 30 s" % at1800.age)
	check(near(fuel_of(at10), fuel_of(at1800)) and near(fuel_of(at1800), 100.0 - 10.0 / 60.0), "the fire keeps %s s of fuel" % fuel_of(at1800))
	check(near(at1800.beds[0][5], at10.beds[0][5]), "the carrot does not grow")
	var last: Dictionary = run_scenario("menu_open_freezes").frames[-1]
	check(near(last.age, 10.0) and near(fuel_of(last), 90.0), "after B, 600 more frames: age 10, fuel 90")
	return true


## game.js:808: resting moves worldAge to the morning, so the carrot jumps to ripe; the fire
## outside burns nothing for the skipped 260 s.
func test_finding_rest_grows_crops_not_fuel() -> bool:
	var fr := frame_at("rest_jumps_crops_not_fuel", 10)
	check(fr.ev.has(notify(Rules.MSG_GOOD_MORNING)) and fr.ev.has("save"), "A at the camp rest spot: save and HEA HOMMIK!")
	check(fr.day == 2 and near(fr.time, 1.0 / 60.0) and near(fr.age, 360.0 + 1.0 / 60.0), "day 2, clock at 0, world age 360 (was 100)")
	check(near(fr.beds[0][5], 1.0) and str(fr.beds[0][6]).contains(Rules.TXT_STAGE_RIPE), "the carrot planted at 50 is ripe")
	check(near(fuel_of(fr), 200.0 - 11.0 / 60.0), "the fire lost 11 frames of fuel, not 260 s (%s)" % fuel_of(fr))
	return true


## game.js:472: the defeat screen stops both clocks; the morning after it turns the day and
## the clock to 0 but leaves worldAge, so crops and fuel lose and gain nothing.
func test_finding_defeat_keeps_world_age() -> bool:
	var hit := frame_at("defeat_freezes", 30)
	check(hit.dead != null and near(hit.age, 200.5) and near(fuel_of(hit), 49.5), "defeat at world age 200.5, fuel 49.5")
	var a := frame_at("defeat_freezes", 40)
	var e := frame_at("defeat_freezes", 50)
	check(not a.paused and a.menu.open == false and e.menu.open == false and not e.ev.has("jump"), "A and E do nothing during the defeat")
	var back := frame_at("defeat_freezes", 90)
	check(back.ev.has("save") and back.day == 2 and near(back.time, 0.0) and near(back.p[0], 992) and near(back.p[1], 992), "at 1 s: camp, day 2, clock 0, save")
	check(near(back.age, 200.5) and near(fuel_of(back), 49.5) and near(back.beds[0][5], hit.beds[0][5]), "world age, fuel and crop unchanged")
	var end := frames_with("defeat_freezes", notify(Rules.MSG_MORNING))
	check(end == [193], "the morning toast at 2.7 s, frame 193 (%s)" % str(end))
	check(near(frame_at("defeat_freezes", 193).age, 200.5), "world age still 200.5 when play resumes")
	return true


## game.js:518 burns only state.buildings: a fire inside a room (state.roomItems) keeps its
## fuel for ever; cooking on it still costs 5 s.
func test_finding_room_stations_never_burn() -> bool:
	var fr := frame_at("interior_fire", 1199)
	check(near(fuel_of(fr, "out"), 30.0) and near(fuel_of(fr, "room"), 50.0), "after 20 s: outside 30, room 50")
	var cook := frame_at("interior_fire", 1220)
	check(near(fuel_of(cook, "room"), 45.0) and cook.inv.roast == 1 and cook.xp == 8, "a roast in the room costs 5 s and gives 8 XP")
	return true


## game.js:31-43, :124: a reload returns to the last save; nothing counts the time between.
## The autosave runs every 10 s of play, so up to 10 s of play can be lost.
func test_finding_reload_returns_to_last_save() -> bool:
	var saves := frames_with("reload_last_save", "save")
	check(saves.size() >= 2 and saves[-2] == 619, "the last save before the reload is the autosave at frame 619 (%s)" % str(saves))
	var fr := frame_at("reload_last_save", 900)
	check(fr.ev.has(notify(Rules.MSG_WELCOME_BACK)), "the reload says Tere tagasi, Simm!")
	check(near(fr.age, 10.0 + 1.0 / 60.0) and near(fuel_of(fr), 90.0 - 1.0 / 60.0), "back at world age 10 and fuel 90, 281 frames of play lost")
	check(fr.beds[0][3] == "carrot", "the planted carrot is in the save")
	var blur := frame_at("reload_last_save", 960)
	var again := frame_at("reload_last_save", 1020)
	check(blur.ev.has("save") and near(again.age, blur.age) and near(fuel_of(again), fuel_of(blur)), "a window blur saves, so the next reload loses nothing")
	return true


## model.js:146: a harvest that needs a bag slot the bag does not have is refused whole; the
## crop stays ripe and the menu stays open. An exact fit to 20 is accepted.
func test_finding_harvest_all_or_nothing() -> bool:
	var full := frame_at("harvest_full_bag", 20)
	check(full.ev.has(notify(Rules.MSG_BAG_FULL)) and full.inv.carrot == 19 and full.xp == 0, "19 carrots and 19 stacks of stone: refused")
	check(full.menu.open and full.beds[0][3] == "carrot" and near(full.beds[0][5], 1.0), "the menu stays open, the carrot stays ripe")
	var fit := frame_at("harvest_exact_fit", 20)
	check(fit.inv.carrot == 20 and fit.xp == 10 and fit.harvested == 1 and fit.slots == 20, "17 + 3 = 20 carrots fit in the last stack")
	return true


## game.js:279: with the 'tools' category the list text replaces the whole list, the fuel
## button with it, so the menu has nothing to focus and the close button has the focus.
func test_finding_tools_filter_drops_fuel_button() -> bool:
	var fr := frame_at("cook_pad_route", 120)
	check(fr.menu.filter == "tools" and fr.menu.cache.is_empty() and fr.menu.active == "close", "RT: tools, nothing focusable")
	check(view_has(fr, ["p", "", Rules.TXT_EMPTY_FILTER]) and not view_has_key(fr, "b", "fuel"), "the empty-category text and no fuel button")
	var back := frame_at("cook_pad_route", 130)
	check(back.menu.filter == "supplies" and back.menu.cache[0] == "fuel", "RT again: supplies, the fuel button is back")
	return true


## game.js:161, :164, :189: an unripe bed's only button (harvest) is disabled and has no
## data-nav, so nothing is focusable, the close button has the focus and A or Enter closes.
func test_finding_unripe_bed_a_closes() -> bool:
	var planted := frame_at("pad_garden_route", 60)
	check(planted.menu.open and planted.menu.cache.is_empty() and planted.menu.active == "close", "after planting, nothing to focus")
	check(view_has(planted, ["b", "harvestButton", Rules.TXT_HARVEST, 1]) and view_has(planted, ["p", "build-note", Rules.TXT_GROW_NOTE]), "the disabled harvest button and the wait note")
	var closed := frame_at("pad_garden_route", 70)
	check(closed.ev.has("input:pad:0") and not closed.menu.open and not closed.paused, "the next A closes the menu")
	return true


## game.js:601-602: a harvest reopens the menu on the plant list with carrot focused, so a
## second A right after the harvest plants a carrot.
func test_finding_double_a_replants_carrot() -> bool:
	var harvested := frame_at("harvest_exact_fit", 20)
	check(harvested.menu.active == "carrot" and harvested.beds[0][3] == null, "after the harvest the focus is on carrot")
	var again := frame_at("harvest_exact_fit", 30)
	check(again.beds[0][3] == "carrot" and again.ev.has("save"), "the second A plants a carrot and saves")
	return true


## game.js:253, :268: a station with any fuel above 0 cooks; the 5 s cost clamps at 0.
func test_finding_low_fuel_cooks_to_zero() -> bool:
	var first := frame_at("furnace_skills", 20)
	check(first.inv.iron == 1 and near(fuel_of(first), 0.0), "2.83 s of fuel smelts an iron bar and ends at 0")
	var second := frame_at("furnace_skills", 30)
	check(second.ev.has(notify(Rules.MSG_NO_FUEL)) and second.inv.iron == 1, "the next A: Lisa jaama kutust.")
	return true


func test_cooking_and_smelting_routes() -> bool:
	var f40 := frame_at("cook_pad_route", 40)
	check(f40.menu.cache == ["fuel", "roast", "bakedPotato", "stew", "cookedFish"] and f40.menu.active == "fuel", "a cold fire: nothing ready, the focus on the fuel button")
	check(view_has(f40, ["b", "fuel", Rules.TXT_FUEL_BUTTON % 0, 0]), "Lisa 1 puit, 0 s")
	var f50 := frame_at("cook_pad_route", 50)
	check(near(fuel_of(f50), 120.0) and f50.inv.wood == 1 and f50.ev.has("save"), "one wood adds 120 s and saves")
	var f70 := frame_at("cook_pad_route", 70)
	check(near(fuel_of(f70), 115.0) and f70.inv.roast == 1 and f70.xp == 8 and f70.ev.has("sound:craft"), "a roast: 5 s, 8 XP, the craft sound")
	check(f70.ev.has(notify(Rules.MSG_DONE % Rules.recipe("roast").name)), "Kupsetatud liha valmis!")
	var f90 := frame_at("cook_pad_route", 90)
	check(f90.ev.has(notify(Rules.MSG_MISSING + "1 " + Rules.NAMES.meat)) and near(fuel_of(f90), 110.0), "no meat: Puudu: 1 Metsloomaliha, no fuel spent")
	check(frame_at("stew_missing", 25).ev.has(notify(Rules.MSG_MISSING + "1 Porgand, 1 Maitsetaim, 1 Joogivesi")), "the stew lists what is missing in cost order")
	check(frame_at("furnace_missing_ore", 15).ev.has(notify(Rules.MSG_MISSING + "1 " + Rules.NAMES.ironOre)), "1 of 2 ore: 1 missing")
	var smelt := frame_at("furnace_skills", 50)
	check(near(fuel_of(smelt), 240.0) and smelt.inv.wood == 0 and smelt.menu.cache[0] == "iron", "smelter: one wood is 240 s; with no wood the fuel button leaves the focus list")
	var slab := frame_at("furnace_skills", 120)
	check(slab.inv.slab == 2 and slab.inv.stone == 2 and frame_at("furnace_skills", 20).inv.ironOre == 2, "mason: 2 slabs from 2 stone; craft 3: iron still costs 2 ore")
	var chest := frame_at("cook_from_chest", 30)
	check(chest.inv.roast == 2 and chest_of(chest).is_empty() == false and int(chest_of(chest).meat) == 1, "two roasts from the chest's meat")
	var order := frame_at("cook_bag_before_chest", 15)
	check(order.inv.meat == 0 and int(chest_of(order).meat) == 2, "the bag pays before the chest")
	var refund := frame_at("cook_full_bag_chest_refund", 15)
	check(refund.ev.has(notify(Rules.MSG_BAG_FULL)) and int(chest_of(refund).meat) == 3 and near(fuel_of(refund), 50.0 - 5.0 / 60.0) and refund.xp == 0, "a full bag puts the chest's meat back")
	var edge := frame_at("chest_radius_edge", 15)
	var past := frame_at("chest_radius_edge", 55)
	check(edge.inv.roast == 1 and past.ev.has(notify(Rules.MSG_MISSING + "1 " + Rules.NAMES.meat)), "a chest at 120 px counts, at 121.75 px it does not")
	return true


func test_menu_focus_and_repeat() -> bool:
	var moves := []
	var last = "start"
	for fr in run_scenario("menu_repeat_timing").frames:
		var k = fr.menu.index
		if k != last:
			moves.append([int(fr.f), k])
			last = k
	check(diff(moves, [[0, null], [5, 0], [20, 1], [280, 2], [370, 3], [450, 4], [700, 3], [780, null]]) == "", "held D-pad: 20, 280, 365, 450 ms; stick 0.399 no, 0.401 yes (%s)" % str(moves))
	var garden_e := frame_at("keys_garden_route", 62)
	check(garden_e.ev.has("input:keydown:KeyE") and garden_e.menu.active == "berries" and garden_e.beds[0][3] == null, "E inside a menu does nothing")
	check(frame_at("furnace_skills", 10).menu.active == "iron", "the first ready recipe gets the focus, past the fuel button")
	check(frame_at("garden_reach_edge", 2).ev.has("jump") and frame_at("garden_reach_edge", 20).menu.kind == "garden", "garden reach: 42 px no, 40.25 px yes")
	check(frame_at("fire_reach_edge", 2).ev.has("jump") and frame_at("fire_reach_edge", 20).menu.kind == "fire", "fire reach: 48 px no, 46.25 px yes")
	check(frames_with("autosave_edge", "save") == [640], "the autosave passes 10 s on the 641st frame")
	return true


## Module calls the recordings do not reach.
func test_direct_edges() -> bool:
	var st := Rules.fresh_state()
	var bed := {"type": "garden", "x": 28, "y": 33}
	check(not Rules.plant_crop(st, bed, "banana"), "an unknown crop is refused")
	check(Rules.plant_crop(st, bed, "potato") and near(bed.planted, 0.0), "planting stamps the world age")
	check(not Rules.plant_crop(st, bed, "carrot") and bed.crop == "potato", "a planted bed refuses a second crop")
	check(not Rules.harvest_crop(st, bed) and st.xp == 0 and bed.crop == "potato", "an unripe bed refuses the harvest")
	st.worldAge = -5.0
	check(near(Rules.crop_progress(st, bed), 0.0), "progress never goes below 0")
	st.worldAge = 1000.0
	check(near(Rules.crop_progress(st, bed), 1.0), "progress stops at 1")
	check(Rules.garden_description(st, bed) == "Kartul \u00b7 %s \u00b7 100%%" % Rules.TXT_STAGE_RIPE, "a ripe bed has no time left")
	st.worldAge = 0.33 * 240.0
	check(Rules.garden_description(st, bed).contains(Rules.TXT_STAGE_MID), "33% is the middle stage")
	st.worldAge = 0.66 * 240.0
	check(Rules.garden_description(st, bed).contains(Rules.TXT_STAGE_LATE), "66% is the late stage")
	st.worldAge = 239.0
	check(Rules.garden_description(st, bed).ends_with(Rules.TXT_TIME_LEFT % 1), "1 s left rounds up to ~1 min")
	check(not Rules.add_item(st, "potato", -1) and not Rules.add_item(st, "banana", 1), "negative amounts and unknown ids are refused")
	st.inventory.stone = 400
	check(not Rules.add_item(st, "potato", 1) and st.inventory.potato == 0, "a full bag refuses a new stack")
	st.inventory.potato = 19
	check(not Rules.add_item(st, "potato", 1), "19 potatoes already take a slot, but 400 stone fill all 20")
	st.inventory.stone = 380
	check(Rules.add_item(st, "potato", 1) and st.inventory.potato == 20, "with 19 stone stacks, 19 + 1 potatoes fit")
	var fire := {"type": "fire", "x": 34, "y": 33}
	st.buildings.append(fire)
	Rules.burn_fuel(st, 1.0)
	check(fire.has("fuel") and near(fire.fuel, 0.0), "a fire without a fuel field burns to 0 and gets the field")
	st.player = {"x": 1104.0, "y": 1100.0, "face": 1, "walk": 0.0}
	check(Rules.near_station(st, "fire") == fire, "the fire is in reach")
	st.inCave = true
	check(Rules.near_station(st, "fire") == null, "no station counts in a cave")
	st.inCave = false
	var roast := Rules.recipe("roast")
	st.skills.craft = 3
	check(Rules.cost_for(st, roast).meat == 1, "craft 3 on a cost of 1 is still 1")
	st.skills.craft = 10
	check(Rules.cost_for(st, roast).meat == 1, "the floor of 1 holds even past the skill's 3 ranks")
	st.skills.craft = 3
	st.inventory.stone = 0
	st.inventory.potato = 0
	st.inventory.wood = 1
	check(not Rules.craft_item(st, {"id": "bench", "output": "meat", "cost": {"wood": 1}}, {"wood": 1}) and st.inventory.wood == 1 and st.inventory.meat == 0, "a recipe that is not cook or smelt is refused, with the wood to pay and room in the bag")
	st.inventory.wood = 0
	st.level = 1
	st.xp = 30
	Rules.gain_xp(st, 3)
	check(st.level == 1 and st.xp == 33, "33 XP is still level 1")
	Rules.gain_xp(st, 7)
	check(st.level == 2 and st.xp == 5 and st.points == 1, "35 XP per level at level 1")
	var w := Rules.new_world(Rules.fresh_state())
	w.started = true
	Rules.key_down(w, "KeyE", true)
	check(w.keys.is_empty() and w.log.is_empty(), "a key repeat is ignored")
	w.death = {"time": 0.0, "restored": false}
	Rules.open_menu(w, "fire")
	check(not w.modal_open and not w.paused, "no menu opens during the defeat")
	w.death = null
	Rules.change_filter(w, 1)
	check(w.filters.fire == "all" and not w.modal_open, "a category change with no menu open does nothing")
	check(Rules.max_health({"skills": {"combat": 2, "guardian": 1}}) == 10, "max hearts: 5 + combat + 3 with guardian")
	return true


## Nothing in the module reads files, the clock, the scene tree or the OS; two worlds share
## nothing; a run leaves the tables as they were.
func test_state_is_in_memory_only() -> bool:
	var f := FileAccess.open("res://production_rules.gd", FileAccess.READ)
	var src := f.get_as_text() if f != null else ""
	for word in ["FileAccess", "Time.", "OS.", "Engine.", "get_tree", "Input.", "ResourceSaver", "DirAccess"]:
		check(not src.contains(word), "the module does not use " + word)
	var bytes := src.to_utf8_buffer()
	var high := 0
	for b in bytes:
		if b > 127:
			high += 1
	check(high == 0, "the module is plain ASCII (%d high bytes)" % high)
	var a := Runner.make_world(scenario("cook_pad_route").setup)
	var b := Runner.make_world(scenario("cook_pad_route").setup)
	a.state.inventory.meat = 99
	a.state.buildings[0].fuel = 77.0
	check(b.state.inventory.meat == 2 and near(b.state.buildings[0].fuel, 0.0), "two worlds from one setup share nothing")
	check(Rules.CROPS.carrot.duration == 180 and Rules.RECIPES[0].cost.meat == 1, "the tables are unchanged after the runs")
	return true


# ---------------------------------------------------------------- the demo scene

const CODE_TO_KEY := {
	"KeyE": KEY_E, "KeyW": KEY_W, "KeyA": KEY_A, "KeyS": KEY_S, "KeyD": KEY_D, "ArrowDown": KEY_DOWN, "ArrowUp": KEY_UP,
	"Enter": KEY_ENTER, "Space": KEY_SPACE, "Escape": KEY_ESCAPE, "PageUp": KEY_PAGEUP, "PageDown": KEY_PAGEDOWN,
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


func tap(s: Node, b: int, frames := 2) -> void:
	s.handle_event(button_event(b, true))
	for i in frames:
		s.tick(1.0 / 60.0)
	s.handle_event(button_event(b, false))
	s.tick(1.0 / 60.0)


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
		"blur":
			out.append("focus_out")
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
	elif e is InputEvent:
		check(s.handle_event(e), "the demo takes %s" % e.as_text())


## Every scenario again, this time through the demo's own input handling: Godot key, pad
## button, trigger and stick events, focus loss, F9 for the reload and F10 for the hit.
## Each recorded browser frame is compared with the demo's world.
func test_scene_routes_match_browser() -> bool:
	var compared := 0
	for sc in scenarios.scenarios:
		var id: String = sc.id
		var gframes := {}
		for x in golden_result(id).frames:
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
	check(s.preset == 0 and s.w.state.player.x == 912, "the demo opens on the camp garden")
	press(s, KEY_E)
	s.tick(1.0 / 60.0)
	check(s.w.modal_open and s.w.menu_kind == "garden" and s.focused() == "carrot", "E opens the empty bed on carrot")
	press(s, KEY_S)
	press(s, KEY_ENTER)
	s.tick(1.0 / 60.0)
	check(s.w.garden_open.crop == "potato" and s.focused() == "close", "S then Enter plants a potato; nothing left to focus")
	press(s, KEY_SPACE)
	s.tick(1.0 / 60.0)
	check(not s.w.modal_open, "Space on the close focus closes the menu")
	s.handle_event(key_event(KEY_D, true))
	for i in 110:
		s.tick(1.0 / 60.0)
	s.handle_event(key_event(KEY_D, false))
	check(Rules.near_station(s.w.state, "fire") != null, "D walks to the fire")
	press(s, KEY_E)
	s.tick(1.0 / 60.0)
	check(s.w.menu_kind == "fire" and s.focused() == "fuel", "E opens the cold fire on the fuel button")
	press(s, KEY_ENTER)
	s.tick(1.0 / 60.0)
	check(near(Rules.near_station(s.w.state, "fire").fuel, 120.0) and s.w.state.inventory.wood == 2, "Enter adds a wood: 120 s")
	press(s, KEY_DOWN)
	press(s, KEY_ENTER)
	s.tick(1.0 / 60.0)
	check(s.w.state.inventory.roast == 1 and s.toast == Rules.MSG_DONE % Rules.recipe("roast").name, "Down, Enter cooks a roast")
	check(DemoText.toast_english(s.toast) == "Roast is ready!", "the toast's English line")
	press(s, KEY_PAGEDOWN)
	check(s.w.filters.fire == "tools" and s.focused() == "close", "PageDown: the tools category, nothing to focus")
	press(s, KEY_PAGEUP)
	press(s, KEY_ESCAPE)
	s.tick(1.0 / 60.0)
	check(not s.w.paused and s.w.filters.fire == "all", "PageUp back to all, Esc closes")
	check(not s.handle_event(key_event(KEY_Q, true)), "an unmapped key is left alone")
	s.handle_event(key_event(KEY_E, true, true))
	s.tick(1.0 / 60.0)
	check(not s.w.modal_open, "a held key's echo does not act (game.js:525 skips e.repeat)")
	s.queue_free()
	return true


func test_scene_pad_route() -> bool:
	var s := _scene()
	check(s.pad_state() == null, "no pad until the first pad event")
	tap(s, JOY_BUTTON_A)
	check(s.w.menu_kind == "garden" and s.pad_state() != null, "A opens the bed")
	tap(s, JOY_BUTTON_DPAD_DOWN)
	tap(s, JOY_BUTTON_A)
	check(s.w.garden_open.crop == "potato", "D-pad down, A plants a potato")
	tap(s, JOY_BUTTON_A)
	check(not s.w.modal_open, "A on the unripe bed closes the menu")
	press(s, KEY_F2)
	tap(s, JOY_BUTTON_A)
	tap(s, JOY_BUTTON_A)
	check(s.w.state.inventory.potato == 4 and s.w.state.xp == 10, "F2, A, A harvests 4 potatoes")
	tap(s, JOY_BUTTON_B)
	press(s, KEY_F4)
	tap(s, JOY_BUTTON_A)
	check(s.w.menu_kind == "furnace" and s.focused() == "iron", "the furnace opens on iron")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.2))
	s.tick(1.0 / 60.0)
	check(s.w.filters.furnace == "all", "RT at 0.2 is not down")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.3))
	s.tick(1.0 / 60.0)
	check(s.w.filters.furnace == "tools", "RT past 0.25 changes the category")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	s.tick(1.0 / 60.0)
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_LEFT, 1.0))
	s.tick(1.0 / 60.0)
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_LEFT, 0.0))
	s.tick(1.0 / 60.0)
	check(s.w.filters.furnace == "all", "LT goes back")
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 0.6))
	s.tick(1.0 / 60.0)
	check(s.focused() == "copper", "the stick moves the focus")
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 0.0))
	s.tick(1.0 / 60.0)
	tap(s, JOY_BUTTON_START)
	check(not s.w.modal_open, "Menu closes")
	var y0: float = s.w.state.player.y
	s.handle_event(motion_event(JOY_AXIS_LEFT_Y, 1.0))
	for i in 60:
		s.tick(1.0 / 60.0)
	check(near(s.w.state.player.y - y0, 105.0, 1e-6), "the left stick walks 105 px in 1 s")
	press(s, KEY_TAB)
	for i in 60:
		s.tick(1.0 / 60.0)
	check(near(s.w.state.player.y - y0, 210.0, 1e-6), "a key press does not drop the pad: the stick keeps walking")
	s.joy_connection(false)
	check(s.pad_state() == null, "a pad going away leaves no pad")
	s.queue_free()
	return true


func test_scene_presets_and_demo_keys() -> bool:
	var s := _scene()
	for i in s.PRESET_KEYS.size():
		press(s, s.PRESET_KEYS[i])
		check(s.preset == i, "%s loads preset %d" % [s.preset_key_name(i), i + 1])
		var want: Array = s.PRESET_SETUPS[i].player
		check(near(s.w.state.player.x, want[0]) and near(s.w.state.player.y, want[1]), "preset %d puts Simm at %s" % [i + 1, str(want)])
		for f in 30:
			s.tick(1.0 / 60.0)
		check(s.w.started and Rules.get_target(s.w) != null, "preset %d has something in reach" % (i + 1))
	check(s.preset_key_name(4) == "F6" and s.preset_key_name(3) == "F4", "F5 is skipped: it saves")
	press(s, KEY_F1)
	press(s, KEY_F9)
	check(s.log_lines[-1] == "demo: nothing saved yet", "F9 with no save does nothing")
	var start: float = s.w.state.worldAge
	press(s, KEY_F12)
	check(near(s.w.state.worldAge, start + 60.0, 1e-6), "F12 plays 60 s")
	press(s, KEY_F5)
	var age: float = s.w.state.worldAge
	for f in 30:
		s.tick(1.0 / 60.0)
	press(s, KEY_F9)
	s.tick(1.0 / 60.0)
	check(near(s.w.state.worldAge, age + 1.0 / 60.0, 1e-6) and s.toast == Rules.MSG_WELCOME_BACK, "F9 loads the F5 save and the 30 frames after it are gone")
	var wood: int = s.w.state.inventory.wood
	press(s, KEY_F11)
	check(s.w.state.inventory.wood == wood + 2, "F11 adds 2 wood and meat")
	press(s, KEY_F10)
	s.tick(1.0 / 60.0)
	check(s.w.death != null, "F10 is the hit that ends in the defeat")
	for f in 170:
		s.tick(1.0 / 60.0)
	check(s.w.death == null and s.toast == Rules.MSG_MORNING, "the morning after it")
	press(s, KEY_F5)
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
	check(DemoText.toast_english(Rules.MSG_MISSING + "1 Porgand, 1 Maitsetaim") == "Missing: 1 carrot, 1 herbs", "the missing list in English")
	s.queue_free()
	return true
