extends SceneTree
## GAME-005 headless tests. From gameplay/GAME-005 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://survival_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const Arena := preload("res://fixtures/arena.gd")

const DemoScene := preload("res://demo/survival_demo.tscn")
const DemoText := preload("res://demo/demo_text.gd")

const TESTS := [
	"test_golden_present",
	"test_hypot_matches_v8",
	"test_map_matches_browser",
	"test_replay_all_scenarios",
	"test_hunger_and_starving",
	"test_starving_tick_lost_under_protection",
	"test_eat_order_and_refusal",
	"test_bag_use_water_and_food",
	"test_desert_heat_thirst_and_oasis",
	"test_heat_timer_kept",
	"test_lava_outdoors",
	"test_eruption",
	"test_volcano_cave_pools",
	"test_defeat_keeps_and_resets",
	"test_clock_dusk_dawn_and_defeat",
	"test_rest_until_morning",
	"test_house_order_on_new_day",
	"test_interrupted_one_heart_checkpoint",
	"test_reload_during_overlay",
	"test_arrow_through_lava_defeat",
	"test_earlier_bat_rewards",
	"test_nups_through_defeat",
	"test_direct_edges",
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
	golden = _load("res://fixtures/browser_survival.json")
	scenarios = _load("res://fixtures/survival_scenarios.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-005: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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
		results[id] = Runner.run(scenario(id), golden.names, golden.item_ids)
	return results[id]


## Compares two values recorded by the two recorders: numbers within 1e-6,
## everything else exactly, lists and maps element by element.
func same_value(a, b) -> bool:
	if (a is float or a is int) and (b is float or b is int):
		return near(a, b)
	if a is Array and b is Array:
		if a.size() != b.size():
			return false
		for i in a.size():
			if not same_value(a[i], b[i]):
				return false
		return true
	if a is Dictionary and b is Dictionary:
		if a.size() != b.size():
			return false
		for k in a:
			if not b.has(k) or not same_value(a[k], b[k]):
				return false
		return true
	return a == b


## A world from a scenario-style setup, started.
func world(setup: Dictionary) -> Dictionary:
	return Runner.make_world(setup, golden.names, golden.item_ids)


## Runs n browser frames at 1/fps with no pad; returns the log lines with their frame.
func step(w: Dictionary, n: int, fps := 60.0) -> Array:
	var out := []
	for i in n:
		w.log.clear()
		Rules.frame(w, 1.0 / fps, null, 0.0)
		for e in w.log:
			out.append([i, str(e)])
	w.log.clear()
	return out


## Frames of a replayed scenario (this module's run) whose events include `needle`.
func frames_with(id: String, needle: String) -> Array:
	var out := []
	for fr in run_scenario(id).frames:
		for e in fr.ev:
			if str(e) == needle:
				out.append(int(fr.f))
				break
	return out


func frame_at(id: String, f: int) -> Dictionary:
	for fr in run_scenario(id).frames:
		if int(fr.f) == f:
			return fr
	return {}


func last_frame(id: String) -> Dictionary:
	var fr: Array = run_scenario(id).frames
	return fr[fr.size() - 1]


func has_line(lines: Array, needle: String) -> bool:
	for l in lines:
		if l[1] == needle:
			return true
	return false


func count_line(lines: Array, needle: String) -> int:
	var n := 0
	for l in lines:
		if l[1] == needle:
			n += 1
	return n


func test_golden_present() -> bool:
	check(golden.has("sources") and golden.sources.has("src/game.js") and golden.sources.has("src/model.js"), "golden has source hashes")
	check(str(golden.sources["src/game.js"]).length() == 64 and str(golden.sources["src/model.js"]).length() == 64, "hashes are sha256")
	check(golden.results.size() == scenarios.scenarios.size() and golden.results.size() == 41, "41 recorded results, one per scenario")
	var names := []
	for f in golden.functions:
		names.append(f.name)
	check(golden.functions.size() == 36, "34 functions and the two key handlers were copied (%d)" % golden.functions.size())
	for n in ["update", "updateDeath", "damagePlayer", "eat", "useBagItem", "sleepUntilMorning", "finishHouseOrder", "lakeWaterNear", "updateArrows", "hitEntity", "start"]:
		check(names.has(n), "the recorder ran the browser's own " + n)
	check(golden.statements.size() == 12, "12 copied statements")
	var sha := FileAccess.get_sha256("res://fixtures/survival_scenarios.json")
	check(sha == golden.scenarios_sha256, "the golden was recorded from this scenario file")
	check(golden.item_ids.has("water") and golden.item_ids.has("stew") and golden.names.has("berries"), "golden carries the inventory ids and names")
	return true


func test_map_matches_browser() -> bool:
	var pts := []
	for y in range(2880, 4289, 16):
		for x in range(3520, 4929, 16):
			pts.append([float(x), float(y)])
	for y in range(1040, 3121, 32):
		for x in range(2560, 4481, 32):
			pts.append([float(x), float(y)])
	for y in range(0, 144 * 32, 96):
		for x in range(0, 192 * 32, 96):
			pts.append([x + 7.25, y + 3.5])
	var m: Dictionary = golden.map_samples
	check(pts.size() == int(m.points), "the same %d sample points" % pts.size())
	var biomes: PackedStringArray = str(m.biome).split(",")
	var lava := str(m.lava)
	var bad_b := 0
	var bad_l := 0
	var lava_n := 0
	for i in pts.size():
		if Rules.biome_at(pts[i][0], pts[i][1]) != biomes[i]:
			bad_b += 1
		var l := Rules.lava_at(pts[i][0], pts[i][1])
		if l:
			lava_n += 1
		if (lava[i] == "1") != l:
			bad_l += 1
	check(bad_b == 0, "biome_at agrees with the browser at every point (%d differ)" % bad_b)
	check(bad_l == 0 and lava_n == 505, "lava_at agrees at every point, 505 on lava (%d differ, %d lava)" % [bad_l, lava_n])
	for pair in m.ages:
		check(Rules.eruption_phase(float(pair[0])) == pair[1], "eruption phase at world age %s is %s" % [str(pair[0]), pair[1]])
	return true


func test_hypot_matches_v8() -> bool:
	var n := 0
	for t in golden.hypot_samples:
		var v := []
		for pair in t:
			var b := PackedByteArray()
			b.resize(8)
			b.encode_u32(0, ("0x" + pair[0]).hex_to_int())
			b.encode_u32(4, ("0x" + pair[1]).hex_to_int())
			v.append(b.decode_double(0))
		if Rules.hypot(v[0], v[1]) == v[2]:
			n += 1
	check(n == golden.hypot_samples.size(), "hypot matches V8 bit for bit (%d of %d)" % [n, golden.hypot_samples.size()])
	return true


func test_replay_all_scenarios() -> bool:
	for r in golden.results:
		var mine: Dictionary = run_scenario(r.id)
		var ok: bool = mine.frames.size() == r.frames.size()
		var first_bad := ""
		if ok:
			for i in r.frames.size():
				var a: Dictionary = mine.frames[i]
				var b: Dictionary = r.frames[i]
				for k in b:
					if not a.has(k) or not same_value(a[k], b[k]):
						ok = false
						first_bad = "frame %s field %s: mine %s, browser %s" % [b.f, k, str(a.get(k)), str(b[k])]
						break
				if not ok:
					break
		else:
			first_bad = "frame count %d against %d" % [mine.frames.size(), r.frames.size()]
		check(ok, "%s replays the browser (%s)" % [r.id, first_bad])
	return true


func notify(msg: String) -> String:
	return "notify:" + msg


func test_hunger_and_starving() -> bool:
	check(near(last_frame("hunger_drains").hunger, 49.55), "hunger falls 0.045 a second: 50 to 49.55 in 10 s")
	var want := {"starve_damage_60fps": [1165, 60.0], "starve_damage_30fps": [583, 30.0], "starve_damage_144fps": [2799, 144.0]}
	for id in want:
		var hit := frames_with(id, notify(Rules.MSG_STARVE))
		check(hit == [want[id][0]], "%s: the first starving heart at frame %d (%s)" % [id, want[id][0], str(hit)])
		var x := frame_at(id, want[id][0])
		check(x.hp == 4 and near(x.inv, 2), "%s: one heart lost, 2 s of protection" % id)
		check(absf(float(x.age) - (0.2 / 0.045 + 15.0)) < 2.0 / want[id][1], "%s: hunger 0.2 runs out after 4.4 s, the heart comes 15 s later (%s)" % [id, str(x.age)])
	check(near(last_frame("starve_damage_60fps").starve, 2.566666667), "the starving timer starts again from 0 after the heart")
	var w := world({"player": [992, 960], "time": 10, "hunger": 0, "starve": 14.99})
	var lines := step(w, 1)
	check(w.state.health == 4 and near(w.state.starve, 0) and has_line(lines, notify(Rules.MSG_STARVE)), "starving past 15 s costs a heart and restarts the timer")
	w = world({"player": [992, 960], "time": 10, "hunger": 0.01, "starve": 14.99})
	step(w, 1)
	check(w.state.health == 5 and near(w.state.starve, 14.99), "while the stomach is not empty the starving timer holds still")
	w = world({"player": [992, 960], "time": 10, "hunger": 0, "starve": 14.0, "inventory": {"berries": 1}})
	Rules.eat(w)
	check(near(w.state.hunger, 25) and near(w.state.starve, 14.0), "eating leaves the starving timer at 14.0: game.js:510 resets it only on a starving heart")
	return true


func test_starving_tick_lost_under_protection() -> bool:
	var id := "starve_tick_lost_under_protection"
	check(frames_with(id, notify(Rules.MSG_STARVE)) == [5], "the starving toast shows at frame 5")
	check(frames_with(id, "sound:hurt").is_empty() and last_frame(id).hp == 5, "no heart is lost: protection was still 0.9 s")
	check(near(frame_at(id, 5).starve, 0) and near(last_frame(id).starve, 0.9), "the timer was reset to 0 anyway: 0.9 s at the end")
	var b := "one_heart_starving_no_reload"
	check(frames_with(b, notify(Rules.MSG_STARVE)) == [89] and frames_with(b, "sound:hurt").is_empty(), "at one heart the protected tick at frame 89 costs nothing")
	check(last_frame(b).hp == 1 and last_frame(b).dead == null, "Simm keeps the last heart")
	var w := world({"player": [992, 960], "time": 10, "hunger": 0, "starve": 14.99, "invulnerable": 0.5})
	var lines := step(w, 1)
	check(w.state.health == 5 and near(w.state.starve, 0) and has_line(lines, notify(Rules.MSG_STARVE)) and not has_line(lines, "sound:hurt"),
		"in memory: a protected starving tick shows the toast, resets the timer and costs no heart")
	return true


func test_eat_order_and_refusal() -> bool:
	var k := "eat_keyboard_order"
	check(frames_with(k, notify(Rules.MSG_ATE % [golden.names.stew, 65])) == [5], "R eats the stew first: +65 hunger")
	check(frames_with(k, notify(Rules.MSG_ATE % [golden.names.berries, 25])) == [20], "the second R eats berries")
	var lk := last_frame(k)
	check(lk.hp == 5 and lk.food.stew == 0 and lk.food.berries == 1, "stew heals 3 hearts up to the cap of 5; one berry left")
	check(near(lk.hunger, 99.97), "hunger 40 + 65, capped at 100, then +25 again at 99.6, then the clock")
	check(frames_with("eat_pad_lt", notify(Rules.MSG_ATE % [golden.names.berries, 25])) == [5], "pad LT eats")
	check(frames_with("eat_without_food", notify(Rules.MSG_NO_FOOD)) == [5], "R with no food shows the hint")
	var m := "eat_in_menu_and_defeat"
	check(frames_with(m, "sound:eat") == [200], "R in the open bag and R during the defeat overlay eat nothing; R at frame 200 eats")
	check(last_frame(m).food.berries == 2, "one berry used out of 3")
	var w := world({"player": [992, 960], "time": 10, "inventory": {"stew": 1, "cookedFish": 1, "roast": 1, "bakedPotato": 1, "carrot": 1, "banana": 1, "berries": 1}})
	var order := []
	for i in 7:
		w.state.hunger = 0.0
		w.log.clear()
		Rules.eat(w)
		for id in Rules.EAT_ORDER:
			if w.log.has(notify(Rules.MSG_ATE % [golden.names[id], Rules.FOOD_VALUES[id][0]])):
				order.append(id)
	check(order == ["stew", "cookedFish", "roast", "bakedPotato", "carrot", "banana", "berries"],
		"R goes stew, cooked fish, roast, baked potato, carrot, banana, berries (%s)" % str(order))
	return true


func test_bag_use_water_and_food() -> bool:
	var id := "bag_use_water_and_food"
	var x2 := frame_at(id, 2)
	check(x2.bag == Rules.BAG_DRANK + " +52.7% \u00b7 " + Rules.BAG_HEAT + " 15%", "water at thirst 47.3 shows +52.7 and heat 14.9 rounded up to 15: " + x2.bag)
	check(x2.menu == "bag" and x2.paused and x2.food.water == 2, "the bag stays open and one water is used")
	var x8 := frame_at(id, 8)
	check(x8.bag == Rules.BAG_DRANK + " +0% \u00b7 " + Rules.BAG_HEAT + " 0%" and x8.food.water == 1, "at thirst 100 water is still used up for the heat: +0 %")
	var x14 := frame_at(id, 14)
	check(x14.bag == Rules.BAG_NOT_NEEDED and x14.food.water == 1, "at thirst 100 and heat 0 the water stays")
	check(not x14.ev.has("save") and not x14.ev.has("sound:eat"), "a refused Use does not save or play a sound")
	check(frame_at(id, 20).bag == Rules.BAG_USED + " " + golden.names.berries, "Use on berries eats them")
	var w := world({"player": [992, 960], "time": 10, "hunger": 100, "inventory": {"berries": 1}})
	check(Rules.use_bag_item(w, "berries") == Rules.BAG_NOT_NEEDED and w.state.inventory.berries == 1, "Use on berries at hunger 100 and full hearts is refused")
	w = world({"player": [992, 960], "time": 10, "hunger": 99.99, "inventory": {"berries": 1}})
	Rules.use_bag_item(w, "berries")
	check(w.state.inventory.berries == 0 and near(w.state.hunger, 100), "at hunger 99.99 the berry is eaten for 0.01")
	return true


func test_desert_heat_thirst_and_oasis() -> bool:
	var d := "desert_heat_and_thirst"
	check(frames_with(d, notify(Rules.MSG_HEAT)) == [1229], "thirst 10 runs out after 12.5 s; the heat heart comes 8 s later at frame 1229")
	var ld := last_frame(d)
	check(near(ld.heat, 44) and near(ld.thirst, 0) and near(ld.heatDamage, 1.5) and ld.hp == 4, "heat 2 a second, heat timer restarted")
	var o := last_frame("desert_oasis")
	check(near(o.thirst, 100) and near(o.heat, 16), "64 px from the oasis thirst rises 7.2 a second; heat still rises")
	var c := last_frame("heat_cools_outside_desert")
	check(near(c.heat, 0) and near(c.heatDamage, 5), "outside the desert heat falls 3 a second; the heat timer stays at 5")
	check(Rules.biome_at(3520, 1600) == "desert" and Rules.biome_at(3584, 2080) == "desert" and Rules.biome_at(992, 960) == "forest", "the real map: desert north of the oasis, forest at the camp")
	var w := world({"player": [Rules.LAKE.x + 69.9, Rules.LAKE.y], "time": 10, "thirst": 50})
	check(Rules.lake_water_near(w.state), "69.9 px from the oasis counts as near")
	w.state.player.x = Rules.LAKE.x + 70.0
	check(not Rules.lake_water_near(w.state), "70 px does not")
	return true


func test_heat_timer_kept() -> bool:
	var id := "desert_heat_timer_kept_after_drinking"
	check(frame_at(id, 60).bag == Rules.BAG_DRANK + " +60% \u00b7 " + Rules.BAG_HEAT + " 0%", "water at thirst 0: +60 % and heat 0 %")
	check(near(frame_at(id, 601).heatDamage, 7.0), "drinking leaves the heat timer at 7.0")
	check(frames_with(id, notify(Rules.MSG_HEAT)) == [4621], "the next heat heart comes 1 s after thirst runs out again, at frame 4621")
	var k := last_frame("defeat_keeps_heat_timers")
	check(near(k.heat, 50.316666667) and near(k.heatDamage, 5.033333333), "a defeat keeps heat and the heat timer (heat 50.3, timer 5.03)")
	check(near(k.thirst, 100) and near(k.starve, 0), "thirst is refilled; the starving timer was reset by the starving heart itself")
	return true


func test_lava_outdoors() -> bool:
	var a := "lava_line_outdoors"
	check(frames_with(a, notify(Rules.MSG_LAVA)) == [0, 121, 242, 363, 484], "on a lava line: a heart and the toast every 121 frames")
	check(near(frame_at(a, 484).dead, 0), "the fifth heart at frame 484 starts the defeat")
	check(last_frame(a).p == [992.0, 992.0] and last_frame(a).day == 2, "Simm wakes at the camp on day 2")
	check(frames_with("lava_line_guardian", notify(Rules.MSG_LAVA)) == [0, 181, 362, 543], "with the guardian skill every 181 frames")
	check(frames_with("lava_walk_in", notify(Rules.MSG_LAVA)) == [28], "walking north from dark stone onto the line hurts at frame 28")
	check(Rules.lava_at(4424, 3469) and not Rules.lava_at(4424, 3524), "lava at (4424, 3469), dark stone at (4424, 3524)")
	var w := world({"player": [4424, 3469], "time": 10, "scene": "volcano"})
	step(w, 60)
	check(w.state.health == 5, "the outdoor lava rule does not run in the cave")
	return true


func test_eruption() -> bool:
	var e := "eruption_near_crater"
	var hits := frames_with(e, notify(Rules.MSG_LAVA))
	check(hits == [660, 781, 902, 1023, 1144], "110 px from the crater: nothing in the warning, then a heart every 2 s from world age 225 (%s)" % str(hits))
	check(near(frame_at(e, 660).age, 225.016666667) and near(frame_at(e, 1144).dead, 0), "the eruption starts at 225 and kills before it ends at 240")
	var t := "eruption_through_defeat"
	check(frames_with(t, notify(Rules.MSG_LAVA)).is_empty(), "an eruption at the camp hurts no one")
	check(near(frame_at(t, 164).age, 220.033333333), "the overlay froze world age")
	check(Rules.eruption_phase(last_frame(t).age) == "erupting" and last_frame(t).hp == 5, "world age 229.3 is in an eruption; the camp is outside the volcano")
	return true


func test_volcano_cave_pools() -> bool:
	var id := "volcano_cave_pool"
	check(frames_with(id, "sound:hurt") == [0, 121, 242], "20 px from a pool: 3 hearts in 5 s")
	var toasts := 0
	for x in run_scenario(id).frames:
		for ev in x.ev:
			if str(ev).begins_with("notify:"):
				toasts += 1
	check(toasts == 0, "the pools show no toast")
	var w := world({"player": [1332, 1344], "time": 10, "scene": "cave"})
	step(w, 60)
	check(w.state.health == 5, "the same spot in the forest cave is safe")
	return true


func test_defeat_keeps_and_resets() -> bool:
	var w := world({"player": [1332, 1344], "time": 120, "worldAge": 500, "scene": "volcano", "health": 1, "hunger": 40, "thirst": 30,
		"heat": 20, "heatDamage": 3, "starve": 5, "effects": {"speed": 10}, "alien": {"x": 1200, "y": 1300, "following": false}})
	step(w, 1)
	check(w.death != null and w.state.health == 0, "the pool takes the last heart")
	var age0: float = w.state.worldAge
	var kept := [w.state.heat, w.state.heatDamage, w.state.starve]
	step(w, 60)
	check(w.death != null and w.death.restored, "1 s into the overlay the world is restored")
	var st: Dictionary = w.state
	check(st.player.x == 992 and st.player.y == 992 and not st.inCave and st.interior == null, "back at the camp spawn, outside")
	check(st.health == 5 and st.hunger == 100 and st.thirst == 100, "hearts, hunger and thirst refilled")
	check(st.day == 2 and st.time == 0, "day 2, time 0")
	check(near(st.worldAge, age0), "world age does not move during the overlay")
	check(near(st.heat, kept[0]) and near(st.heatDamage, 3) and near(st.starve, 5) and near(kept[0], 20 - 3.0 / 60),
		"heat, the heat timer and the starving timer stand still through the overlay and are not reset")
	check(st.caveKind == "volcano", "caveKind is kept")
	check(near(st.effects.speed, 10 - 61.0 / 60.0, 1e-6), "effects keep counting down during the overlay")
	check(st.alien.inCave and near(st.alien.x, 1200), "a waiting Nups stays in the cave")
	var lines := step(w, 103)
	check(w.death == null and has_line(lines, notify(Rules.MSG_MORNING)), "control returns at 2.7 s with the morning toast")
	check(near(w.invulnerable, 1.283333333, 1e-6), "with 1.28 s left of the 3 s of protection")
	return true


func test_clock_dusk_dawn_and_defeat() -> bool:
	check(frames_with("dawn_natural", notify(Rules.MSG_DAWN)) == [3], "the clock wraps at 360 and the dawn toast shows")
	var ld := last_frame("dawn_natural")
	check(ld.nights == 1 and ld.xp == 20 and ld.day == 2, "a night lived through counts and pays 20 XP")
	var n := "defeat_at_night"
	var ln := last_frame(n)
	check(ln.day == 3 and ln.nights == 1 and ln.xp == 0, "a defeat at night: day 3, no night counted, no XP")
	check(frames_with(n, notify(Rules.MSG_DAWN)).is_empty() and near(frame_at(n, 164).age, 690.033333333), "no dawn toast and no jump in world age")
	check(run_scenario(n).world.zombies.is_empty(), "the zombies are gone")
	check(last_frame("defeat_by_day").day == 2, "a defeat by day also goes to the next morning")
	var w := world({"player": [992, 960], "time": 299.99})
	var lines := step(w, 1)
	check(has_line(lines, notify(Rules.MSG_NIGHT)) and w.zombies.size() == 4, "time 300 starts the night with 4 zombies")
	return true


func test_rest_until_morning() -> bool:
	var d := "rest_at_camp_by_day"
	var x5 := frame_at(d, 5)
	check(x5.ev.has(notify(Rules.MSG_GOOD_MORNING)) and x5.day == 2, "E at the camp rest spot by day sleeps to the next morning")
	check(near(x5.age, 360.016666667), "world age jumps by 310")
	var ld := last_frame(d)
	check(ld.nights == 1 and ld.xp == 0 and ld.hp == 5, "a night counted, no XP, full hearts")
	check(near(ld.hunger, 24.98125) and near(ld.thirst, 50), "hunger raised to 25 and thirst to 50")
	var n := "rest_at_camp_at_night"
	check(run_scenario(n).world.zombies.is_empty() and last_frame(n).nights == 1, "resting at night clears the zombies")
	check(frames_with("rest_pad_a", notify(Rules.MSG_GOOD_MORNING)) == [5], "pad A rests too")
	check(frames_with("rest_out_of_reach", "interact") == [5] and last_frame("rest_out_of_reach").day == 1, "36 px from the rest spot E does not rest")
	var b := last_frame("rest_in_bed")
	check(b.day == 2 and near(b.hunger, 59.9775) and near(b.thirst, 70), "the bed: hunger 60 and thirst 70 are kept")
	var w := world({"player": [Rules.CAMP_REST.x, Rules.CAMP_REST.y], "time": 50, "scene": "cave"})
	Rules.interact(w)
	check(w.state.day == 1 and w.log.has("interact"), "in a cave the same coordinates do not rest")
	return true


func test_house_order_on_new_day() -> bool:
	var a := "house_ready_after_defeat"
	check(frames_with(a, "sound:build") == [165], "the ordered house is built on the first frame after the overlay")
	check(same_value(last_frame(a).home, [1, null]), "home level 1, no order left")
	var r := frame_at("house_ready_after_rest", 5)
	check(r.ev.count(notify(Rules.MSG_HOUSE_READY)) == 2 and r.ev.count("save") == 2, "resting into the ready day shows the house toast twice and saves twice")
	var t := "house_three_rests"
	check(frames_with(t, notify(Rules.MSG_GOOD_MORNING)) == [5, 15], "two good mornings")
	check(frames_with(t, "sound:build") == [25], "the third rest builds a 3-day house")
	var lt := last_frame(t)
	check(lt.day == 4 and lt.nights == 3 and same_value(lt.home, [1, null]), "day 4, three nights counted, under one second of play")
	var w := world({"player": [992, 960], "day": 2, "time": 10, "order": {"level": 1, "readyDay": 3}})
	step(w, 10)
	check(Rules.home_state(w.state).level == 0, "before the ready day nothing happens")
	w.state.day = 3
	Rules.enter_house(w, "test-room", {"x": 1032, "y": 1018})
	check(Rules.home_state(w.state).level == 1, "entering any house on the ready day finishes the order")
	return true


func test_interrupted_one_heart_checkpoint() -> bool:
	var id := "one_heart_starving_reload"
	check(near(frame_at(id, 2).inv, 0) and frame_at(id, 2).ev.has(notify(Rules.MSG_WELCOME_BACK)), "the load at frame 2 drops the 2 s of protection")
	check(frames_with(id, "sound:hurt") == [90] and near(frame_at(id, 90).dead, 0), "the starving tick at frame 90 now takes the last heart")
	check(frames_with("one_heart_starving_no_reload", "sound:hurt").is_empty(), "without the load the same tick is harmless")
	check(last_frame(id).day == 2 and last_frame(id).p == [992.0, 992.0], "Simm wakes at the camp on day 2")
	return true


func test_reload_during_overlay() -> bool:
	var b := "reload_during_overlay_after_blur"
	check(frame_at(b, 31).ev.has("save") and frame_at(b, 31).hp == 0, "a blur during the overlay saves 0 hearts")
	var x40 := frame_at(b, 40)
	check(near(x40.dead, 0) and not x40.ev.has("sound:hurt") and x40.inCave, "the load starts the defeat again from 0 hearts, still in the cave")
	check(last_frame(b).day == 2, "the day still moves by one")
	var n := "reload_during_overlay_without_blur"
	check(frame_at(n, 40).ev.has("sound:hurt") and near(frame_at(n, 40).dead, 0), "without the blur the load puts Simm back at the pool, which takes the heart again")
	check(last_frame(n).day == 2, "day 2")
	var r := "reload_after_restore"
	check(near(frame_at(r, 92).inv, 0) and frame_at(r, 92).hp == 5, "a load after the restore loses the 3 s of protection")
	return true


func test_arrow_through_lava_defeat() -> bool:
	var id := "arrow_through_lava_defeat"
	check(frames_with(id, "sound:arrow") == [21] and near(frame_at(id, 35).dead, 0), "an arrow is in flight when the pool takes the last heart")
	check(same_value(frame_at(id, 36).arrows, frame_at(id, 192).arrows) and frame_at(id, 192).arrows.size() == 1, "the arrow is frozen through the overlay")
	check(not frame_at(id, 96).inCave and frame_at(id, 96).arrows[0][4], "Simm is home; the arrow still belongs to the cave")
	check(frames_with(id, notify(Rules.MSG_LOOT)) == [206], "the arrow moves again after the overlay and kills volcano bat 9 at frame 206")
	var l := last_frame(id)
	check(l.xp == 8 and l.bats[9] <= 0, "8 XP for a bat Simm cannot see")
	check(l.drops.size() == 1 and l.drops[0][0] == "cloth" and not l.drops[0][4], "the cloth is dropped as an outdoor drop")
	check(near(l.drops[0][2], 1471.82259139) and near(l.drops[0][3], 1353.321506093), "at the bat's cave coordinates")
	check(l.caveKind == "volcano" and not l.inCave, "caveKind volcano is kept outdoors")
	return true


func test_earlier_bat_rewards() -> bool:
	var id := "bat_kill_defeat_return_reload"
	check(frame_at(id, 2).bats[0] <= 0 and frame_at(id, 2).xp == 8, "bat 0 is killed before the defeat")
	check(frame_at(id, 300).bats[0] <= 0 and frame_at(id, 300).inCave, "back in the cave after the defeat bat 0 is still dead")
	check(frame_at(id, 340).bats.slice(0, 4) == [1, 1, 1, 2], "a load rebuilds every bat")
	check(last_frame(id).xp == 8 and last_frame(id).drops.size() == 1 and last_frame(id).drops[0][4], "the XP and the cave drop stay")
	return true


func test_nups_through_defeat() -> bool:
	var wt := last_frame("nups_waiting_in_volcano_lava_defeat")
	check(same_value(wt.alien, [1200, 1300, true]) and not wt.inCave, "a waiting Nups stays in the volcano cave while Simm wakes outside")
	var fl := last_frame("nups_following_in_volcano_lava_defeat")
	check(same_value(fl.alien, [971.957073572, 994.526055102, false]), "a following Nups comes outdoors and walks to Simm")
	return true


func test_direct_edges() -> bool:
	# Eruption radius 140 px: find a direction where neither point is on a lava line.
	var found := false
	for i in 72:
		var a := i * TAU / 72
		var p1 := Vector2(Rules.VOLCANO) + Vector2(cos(a), sin(a)) * 139.9
		var p2 := Vector2(Rules.VOLCANO) + Vector2(cos(a), sin(a)) * 140.1
		if Rules.lava_at(p1.x, p1.y) or Rules.lava_at(p2.x, p2.y):
			continue
		var w := world({"player": [p1.x, p1.y], "time": 10, "worldAge": 230})
		step(w, 1)
		var w2 := world({"player": [p2.x, p2.y], "time": 10, "worldAge": 230})
		step(w2, 1)
		check(w.state.health == 4 and w2.state.health == 5, "the eruption reaches 139.9 px, not 140.1 px")
		var w3 := world({"player": [p1.x, p1.y], "time": 10, "worldAge": 224.9})
		step(w3, 1)
		check(w3.state.health == 5, "the warning phase does not hurt")
		found = true
		break
	check(found, "a direction off the lava lines exists")
	# The 3-tile clear ring around the crater.
	var inner := 0
	var outer := 0
	for y in range(3584 - 160, 3584 + 160, 2):
		for x in range(4224 - 160, 4224 + 160, 2):
			var tx := x / 32.0
			var ty := y / 32.0
			if absf(sin(tx * 0.41) + cos(ty * 0.39)) >= 0.10:
				continue
			var r := Rules.hypot(tx - 132, ty - 112)
			if r <= 3 and Rules.lava_at(x, y):
				inner += 1
			if r > 3 and not Rules.lava_at(x, y) and Rules.biome_at(x, y) == "volcano":
				outer += 1
	check(inner == 0 and outer == 0, "lava lines stop 3 tiles from the crater centre (%d inside, %d missing outside)" % [inner, outer])
	# Pool radius 24 px.
	var pw := world({"player": [11 * 32 + 23.99, 25 * 32], "time": 10, "scene": "volcano"})
	step(pw, 1)
	var pw2 := world({"player": [11 * 32 + 24.0, 25 * 32], "time": 10, "scene": "volcano"})
	step(pw2, 1)
	check(pw.state.health == 4 and pw2.state.health == 5, "a pool hurts within 23.99 px, not at 24 px")
	# Rest reach 35 px.
	var rw := world({"player": [Rules.CAMP_REST.x + 34.99, Rules.CAMP_REST.y], "time": 10})
	Rules.interact(rw)
	var rw2 := world({"player": [Rules.CAMP_REST.x + 35.0, Rules.CAMP_REST.y], "time": 10})
	Rules.interact(rw2)
	check(rw.state.day == 2 and rw2.state.day == 1, "the rest spot reaches 34.99 px, not 35 px")
	# Eating at exactly 100.
	var ew := world({"player": [992, 960], "time": 10, "hunger": 100, "inventory": {"berries": 1}})
	Rules.eat(ew)
	check(ew.state.inventory.berries == 1 and ew.log.is_empty(), "at hunger 100 and full hearts R does nothing, with no toast")
	ew = world({"player": [992, 960], "time": 10, "hunger": 100, "health": 4, "inventory": {"berries": 1}})
	Rules.eat(ew)
	check(ew.state.inventory.berries == 0 and ew.state.health == 5, "at hunger 100 with a heart missing R eats for the heart")
	# Water at thirst 100.
	var ww := world({"player": [992, 960], "time": 10, "heat": 0.01, "inventory": {"water": 1}})
	Rules.use_bag_item(ww, "water")
	check(ww.state.inventory.water == 0 and ww.state.heat == 0, "at thirst 100 and heat 0.01 water is used")
	# Heat timer above 8.
	var hw := world({"player": [3520, 1600], "time": 10, "thirst": 0, "heatDamage": 7.99})
	step(hw, 1)
	var hw2 := world({"player": [3520, 1600], "time": 10, "thirst": 0, "heatDamage": 7.98})
	step(hw2, 1)
	check(hw.state.health == 4 and hw2.state.health == 5, "the heat heart comes once the timer passes 8 (8.0067 hurts, 7.9967 does not)")
	# The thirst floor: thirst 0.01 in the desert reaches 0 and only then the heat timer runs.
	var tw := world({"player": [3520, 1600], "time": 10, "thirst": 0.01, "heatDamage": 2})
	step(tw, 1)
	check(tw.state.thirst == 0 and near(tw.state.heatDamage, 2 + 1.0 / 60), "the heat timer runs on the frame thirst reaches 0")
	# Eating just under 100, the stew's hearts, and the defeat guard inside eat itself (keys and pad stop earlier).
	ew = world({"player": [992, 960], "time": 10, "hunger": 99.99, "inventory": {"berries": 1}})
	Rules.eat(ew)
	check(ew.state.inventory.berries == 0 and near(ew.state.hunger, 100), "at hunger 99.99 and full hearts a berry is eaten for 0.01")
	ew = world({"player": [992, 960], "time": 10, "hunger": 10, "health": 1, "inventory": {"stew": 1}})
	ew.death = {"time": 0.0, "restored": false}
	Rules.eat(ew)
	check(ew.state.inventory.stew == 1 and near(ew.state.hunger, 10) and ew.log.is_empty(), "eat does nothing during the defeat")
	ew.death = null
	Rules.eat(ew)
	check(ew.state.health == 4 and near(ew.state.hunger, 75), "stew at 1 heart gives 3 hearts and 65 hunger")
	# Night starts at 300, not earlier.
	var nw := world({"player": [992, 960], "time": 295})
	var nl := step(nw, 60)
	check(nw.zombies.is_empty() and not has_line(nl, notify(Rules.MSG_NIGHT)), "from 295 s to 296 s no night starts")
	return true


const CODE_TO_KEY := {
	"Space": KEY_SPACE, "Escape": KEY_ESCAPE, "KeyA": KEY_A, "KeyD": KEY_D, "KeyW": KEY_W, "KeyS": KEY_S,
	"KeyE": KEY_E, "KeyR": KEY_R, "KeyI": KEY_I,
}
const STD_TO_GODOT := {0: JOY_BUTTON_A, 1: JOY_BUTTON_B, 2: JOY_BUTTON_X, 3: JOY_BUTTON_Y, 4: JOY_BUTTON_LEFT_SHOULDER,
	5: JOY_BUTTON_RIGHT_SHOULDER, 8: JOY_BUTTON_BACK, 9: JOY_BUTTON_START, 12: JOY_BUTTON_DPAD_UP, 13: JOY_BUTTON_DPAD_DOWN,
	14: JOY_BUTTON_DPAD_LEFT, 15: JOY_BUTTON_DPAD_RIGHT}
const STD_TRIGGERS := {6: JOY_AXIS_TRIGGER_LEFT, 7: JOY_AXIS_TRIGGER_RIGHT}
## Every scenario whose events a player can cause in the demo: keys, pad, focus loss,
## the bag (I, Esc, F12 for water), F5 save, F9 load and F10 for the volcano cave.
const ROUTED := ["hunger_drains", "starve_damage_60fps", "starve_damage_30fps", "starve_tick_lost_under_protection",
	"eat_keyboard_order", "eat_pad_lt", "eat_without_food", "eat_in_menu_and_defeat", "desert_heat_and_thirst", "desert_oasis",
	"desert_heat_timer_kept_after_drinking", "heat_cools_outside_desert", "lava_line_outdoors", "lava_line_guardian",
	"lava_walk_in", "eruption_near_crater", "volcano_cave_pool", "arrow_through_lava_defeat", "defeat_at_night",
	"defeat_by_day", "dawn_natural", "rest_at_camp_by_day", "rest_at_camp_at_night", "rest_pad_a", "rest_out_of_reach",
	"house_ready_after_defeat", "house_ready_after_rest", "house_three_rests", "eruption_through_defeat",
	"one_heart_starving_no_reload", "one_heart_starving_reload", "reload_during_overlay_after_blur",
	"reload_during_overlay_without_blur", "reload_after_restore", "nups_waiting_in_volcano_lava_defeat",
	"nups_following_in_volcano_lava_defeat", "defeat_keeps_heat_timers"]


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


## Turns one scenario event into the Godot events a player would cause. `pad` holds the
## previous pad state so only changes become events, as a real device sends them.
func godot_events(ev: Dictionary, pad: Dictionary) -> Array:
	var out := []
	match ev.do:
		"keydown":
			out.append(key_event(CODE_TO_KEY[ev.code], true, bool(ev.get("repeat", false))))
		"keyup":
			out.append(key_event(CODE_TO_KEY[ev.code], false))
		"menu":
			out.append(key_event(KEY_I, true) if ev.get("kind", "") == "bag" else null)
			out.append(key_event(KEY_I, false))
		"close":
			out.append(key_event(KEY_ESCAPE, true))
			out.append(key_event(KEY_ESCAPE, false))
		"use":
			out.append(key_event(KEY_F12, true) if ev.id == "water" else null)
			out.append(key_event(KEY_F12, false))
		"save":
			out.append(key_event(KEY_F5, true))
			out.append(key_event(KEY_F5, false))
		"reload":
			out.append(key_event(KEY_F9, true))
			out.append(key_event(KEY_F9, false))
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


func test_scene_routes_match_browser() -> bool:
	var compared := 0
	for id in ROUTED:
		var sc := scenario(id)
		var g := golden_result(id)
		var gframes := {}
		for x in g.frames:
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
			s.tick(dt)
			if gframes.has(f):
				var mine := Runner.snapshot(s.w, f, s.last_events)
				var gx: Dictionary = gframes[f]
				for k in gx:
					var ok: bool
					if k == "ev":
						var want := []
						for x in gx.ev:
							if not str(x).begins_with("input"):
								want.append(x)
						ok = same_value(want, mine.ev)
					else:
						ok = same_value(gx[k], mine[k])
					if not ok and bad == "":
						bad = "f%d %s: browser %s, demo %s" % [f, k, str(gx[k]).left(200), str(mine[k]).left(200)]
				compared += 1
		check(bad == "", "%s through the demo's input (%s)" % [id, bad])
		s.queue_free()
	check(compared == 916, "frames compared through the demo: %d" % compared)
	print("    scene routes: %d scenarios, %d recorded frames compared" % [ROUTED.size(), compared])
	return true


func test_scene_keyboard_route() -> bool:
	var s := _scene()
	check(s.preset == 0 and s.w.state.player.x == 970, "the demo opens on the camp at dusk")
	press(s, KEY_R)
	s.tick(1.0 / 60.0)
	check(s.last_events.has(notify(Rules.MSG_ATE % [golden.names.stew, 65])) and s.w.state.health == 5, "R eats the stew first and heals to 5")
	press(s, KEY_R)
	s.tick(1.0 / 60.0)
	check(s.w.state.inventory.berries == 2, "the second R eats berries")
	press(s, KEY_E)
	s.tick(1.0 / 60.0)
	check(s.w.state.day == 2 and s.last_events.count(notify(Rules.MSG_HOUSE_READY)) == 2, "E 33 px from the rest spot sleeps to day 2 and the ordered house is ready")
	check(s.toast == Rules.MSG_HOUSE_READY and s.toast_english(s.toast).begins_with("Your house is ready"), "the toast and its English line")
	press(s, KEY_I)
	check(s.w.paused and s.w.menu_kind == "bag", "I opens the bag")
	press(s, KEY_R)
	s.tick(1.0 / 60.0)
	check(s.w.state.inventory.berries == 2, "R in the open bag eats nothing")
	press(s, KEY_ESCAPE)
	check(not s.w.paused, "Esc closes it")
	s.load_setup({"player": [4424, 3524], "time": 10})
	s.handle_event(key_event(KEY_W, true))
	for i in 30:
		s.tick(1.0 / 60.0)
	s.handle_event(key_event(KEY_W, false))
	check(s.w.state.health == 4 and s.toast == Rules.MSG_LAVA, "W walks onto the lava line and it burns")
	check(not s.handle_event(key_event(KEY_Q, true)), "an unmapped key is left alone")
	s.queue_free()
	return true


func test_scene_pad_route() -> bool:
	var s := _scene()
	check(s.pad_state() == null, "no pad until the first pad event")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_LEFT, 0.2))
	s.tick(1.0 / 60.0)
	check(s.w.state.inventory.stew == 1, "LT at 0.2 is not down")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_LEFT, 0.3))
	s.tick(1.0 / 60.0)
	check(s.w.state.inventory.stew == 0 and s.last_events.has("sound:eat"), "LT past 0.25 eats")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_LEFT, 0.0))
	s.tick(1.0 / 60.0)
	s.handle_event(button_event(JOY_BUTTON_A, true))
	s.tick(1.0 / 60.0)
	check(s.w.state.day == 2, "A at the rest spot sleeps to the next morning")
	s.handle_event(button_event(JOY_BUTTON_A, false))
	s.tick(1.0 / 60.0)
	s.handle_event(button_event(JOY_BUTTON_BACK, true))
	s.tick(1.0 / 60.0)
	check(s.w.paused and s.w.menu_kind == "bag", "View opens the bag")
	s.handle_event(button_event(JOY_BUTTON_BACK, false))
	s.handle_event(button_event(JOY_BUTTON_B, true))
	s.tick(1.0 / 60.0)
	check(not s.w.paused, "B closes it")
	s.handle_event(button_event(JOY_BUTTON_B, false))
	var x0: float = s.w.state.player.x
	s.handle_event(motion_event(JOY_AXIS_LEFT_X, 1.0))
	for i in 60:
		s.tick(1.0 / 60.0)
	check(near(s.w.state.player.x - x0, 105, 1e-6), "the left stick walks 105 px in 1 s")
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
		check(s.w.started, "preset %d runs" % (i + 1))
	check(s.preset_key_name(4) == "F6" and s.preset_key_name(3) == "F4", "F5 is skipped: it saves")
	press(s, KEY_F8)
	press(s, KEY_F5)
	press(s, KEY_F9)
	check(near(s.w.invulnerable, 0) and s.w.state.health == 1, "F5 then F9 on one heart drops the protection")
	var dead_at := -1
	for f in 120:
		s.tick(1.0 / 60.0)
		if s.w.death != null and dead_at < 0:
			dead_at = f
	check(dead_at >= 0 and dead_at < 100, "the next starving tick is the defeat (frame %d after the load)" % dead_at)
	press(s, KEY_F1)
	press(s, KEY_F10)
	check(s.w.state.inCave and s.w.state.caveKind == "volcano", "F10 enters the volcano cave")
	press(s, KEY_F10)
	check(not s.w.state.inCave and near(s.w.state.player.x, Rules.VOLCANO.x), "F10 again leaves it at the volcano")
	var water: int = s.w.state.inventory.water
	press(s, KEY_F11)
	check(s.w.state.inventory.water == water + 2, "F11 adds 2 water, berries and stew")
	s.w.state.thirst = 40.0
	press(s, KEY_F12)
	check(s.w.paused and s.w.bag_feedback == Rules.BAG_DRANK + " +60% \u00b7 " + Rules.BAG_HEAT + " 0%", "F12 is the bag Use on water")
	press(s, KEY_ESCAPE)
	press(s, KEY_TAB)
	check(s.w.terrain.sheltered, "Tab turns the demo shelter flag on")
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
	s.queue_free()
	return true
