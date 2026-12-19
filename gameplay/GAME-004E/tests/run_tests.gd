extends SceneTree
## GAME-004E headless tests. From gameplay/GAME-004E run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://nups_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const Arena := preload("res://fixtures/arena.gd")
const DemoScene := preload("res://demo/nups_demo.tscn")
const DemoText := preload("res://demo/demo_text.gd")

const TESTS := [
	"test_golden_present",
	"test_hypot_matches_v8",
	"test_every_scenario_matches_browser",
	"test_slowed_matches_browser",
	"test_meteor_lands_after_55_seconds_or_on_day_two",
	"test_greeting_range_reward_and_order",
	"test_commands_range_scene_and_guards",
	"test_pad_b_order_and_build_mode",
	"test_following_step_stop_and_frame_rates",
	"test_following_blocked_by_water_and_pillar",
	"test_boat_and_house_freeze_nups",
	"test_scene_changes_take_a_following_nups",
	"test_defeat_and_morning",
	"test_nest_work_periods_and_batches",
	"test_nest_work_edges_and_full_bag",
	"test_nest_work_through_pauses_and_reload",
	"test_load_defaults",
	"test_slowed_ranges",
	"test_module_save_round_trip",
	"test_targets_score_and_lock",
	"test_target_ranges_and_actions",
	"test_codex_cases_90eeba8",
	"test_direct_edges",
	"test_scene_routes_match_browser",
	"test_scene_keyboard_route",
	"test_scene_pad_route",
	"test_scene_view_and_menu_buttons",
	"test_scene_presets_and_checkpoint",
	"test_demo_text_covers_every_toast",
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
	golden = _load("res://fixtures/browser_nups.json")
	scenarios = _load("res://fixtures/nups_scenarios.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-004E: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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
		results[id] = Runner.run(scenario(id), golden_result(id), golden.names, golden.item_ids)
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


## The recorded snapshot of scenario `id` at frame `f` (browser side).
func at(id: String, f: int) -> Dictionary:
	for fr in golden_result(id).frames:
		if int(fr.f) == f:
			return fr
	return {}


## The browser's Nups position at frame `f`, exact, from the track.
func nups_at(id: String, f: int) -> Array:
	var path := Runner.expand_track(golden_result(id).track, int(scenario(id).frames))
	var s: String = path[f][2]
	return [Runner.from_bits(s.substr(0, 16)), Runner.from_bits(s.substr(16, 16))]


## The browser's Simm position at frame `f`, exact, from the track.
func simm_at(id: String, f: int) -> Array:
	var path := Runner.expand_track(golden_result(id).track, int(scenario(id).frames))
	var s: String = path[f][0]
	return [Runner.from_bits(s.substr(0, 16)), Runner.from_bits(s.substr(16, 16))]


## Frames whose browser snapshot logged `text` (a prefix of a log line).
func frames_with(id: String, text: String) -> Array:
	var out := []
	for fr in golden_result(id).frames:
		for e in fr.ev:
			if str(e).begins_with(text):
				out.append(int(fr.f))
				break
	return out


# ---------------------------------------------------------------- goldens

func test_golden_present() -> bool:
	check(golden.has("sources") and golden.sources.has("src/game.js"), "golden has source hashes")
	check(golden.results.size() == scenarios.scenarios.size(), "one recorded result per scenario")
	var names := []
	for f in golden.functions:
		names.append(f.name)
	for n in ["alienCommand", "moveAlienScene", "updateAlien", "slowed", "addOrDrop", "update", "readPad", "blocked", "updateDeath", "keydown handler",
			"getTarget", "chooseTarget", "interact", "extraInteract"]:
		check(names.has(n), "the recorder copied the browser's %s" % n)
	for k in ["hud_target", "alien_load", "load_merge", "enter_cave", "exit_cave"]:
		check(golden.statements.has(k), "the recorder ran the browser statement %s" % k)
	check(golden.item_ids.has("star") and golden.item_ids.has("berries"), "golden carries the inventory ids")
	var sha := FileAccess.get_sha256("res://fixtures/nups_scenarios.json")
	check(sha == golden.scenarios_sha256, "golden was recorded from this scenario file")
	return true


func test_hypot_matches_v8() -> bool:
	var exact := 0
	for t in golden.hypot_samples:
		if Rules.hypot(Runner.from_bits(t[0]), Runner.from_bits(t[1])) == Runner.from_bits(t[2]):
			exact += 1
	check(exact == golden.hypot_samples.size(), "hypot equals V8 Math.hypot bit for bit (%d of %d)" % [exact, golden.hypot_samples.size()])
	return true


## Every scenario: the same snapshot frames, every snapshot equal, Nups's
## position equal to the bit on every frame, and Simm where the browser had it.
func test_every_scenario_matches_browser() -> bool:
	var frames := 0
	for s in scenarios.scenarios:
		var r := run_scenario(s.id)
		var g := golden_result(s.id)
		var gf: Array = g.frames
		var mf: Array = r.frames
		var gi := []
		var mi := []
		for x in gf:
			gi.append(int(x.f))
		for x in mf:
			mi.append(int(x.f))
		check(gi == mi, "%s: snapshots at the same frames (%s vs %s)" % [s.id, str(gi.slice(0, 12)), str(mi.slice(0, 12))])
		var bad := 0
		for i in mini(gf.size(), mf.size()):
			if not same_value(mf[i], gf[i]):
				bad += 1
				if bad <= 2:
					for k in gf[i]:
						if not same_value(mf[i].get(k), gf[i][k]):
							printerr("    %s f%d %s: godot %s browser %s" % [s.id, int(gf[i].f), k, str(mf[i].get(k)), str(gf[i][k])])
		check(bad == 0, "%s: %d of %d snapshots differ" % [s.id, bad, gf.size()])
		var off := -1
		for f in int(s.frames):
			if r.nups[f] != r.path[f][2]:
				off = f
				break
		check(off == -1, "%s: Nups equals the browser to the bit on every frame (first difference at f%d)" % [s.id, off])
		check(r.simm_still_mismatch.is_empty(), "%s: Simm stands where the browser had Simm after the inputs (%s)" % [s.id, str(r.simm_still_mismatch.slice(0, 5))])
		check(r.simm_end_mismatch.is_empty(), "%s: Simm ends every frame where the browser had Simm (%s)" % [s.id, str(r.simm_end_mismatch.slice(0, 5))])
		frames += int(s.frames)
	check(frames > 15000, "the scenarios cover more than 15,000 frames (%d)" % frames)
	return true


func test_slowed_matches_browser() -> bool:
	var same := 0
	for p in golden.slowed_probes:
		var st := Rules.fresh_state(golden.item_ids)
		var w := Rules.new_world(st, Arena.new(), golden.names, golden.item_ids)
		st.skills.star = 1
		st.skills.frost = p.frost
		st.inCave = p.simmCave
		st.alienFriend = p.friend
		st.alienFollowing = p.following
		st.alien = {"x": 1000.0, "y": 1000.0, "inCave": p.alienCave}
		var e := {"x": Runner.from_bits(p.e[0]), "y": Runner.from_bits(p.e[1])}
		if Rules.slowed(w, e) == p.slowed:
			same += 1
	check(same == golden.slowed_probes.size(), "slowed() agrees with the browser on %d of %d cases" % [same, golden.slowed_probes.size()])
	return true


# ---------------------------------------------------------------- focused checks
# These read the Godot replay (not the golden), so a change to the module shows up
# here with a readable message even before the full comparison above.

## Godot snapshot of scenario `id` at frame `f`.
func mine_at(id: String, f: int) -> Dictionary:
	for fr in run_scenario(id).frames:
		if int(fr.f) == f:
			return fr
	return {}


## Frames of the Godot replay whose log has a line starting with `text`.
func mine_with(id: String, text: String) -> Array:
	var out := []
	for fr in run_scenario(id).frames:
		for e in fr.ev:
			if str(e).begins_with(text):
				out.append(int(fr.f))
				break
	return out


## The Godot replay's log at frame `f` without the input lines.
func mine_ev(id: String, f: int) -> Array:
	var out := []
	for e in mine_at(id, f).get("ev", []):
		if not str(e).begins_with("input"):
			out.append(str(e))
	return out


## Nups in the Godot replay at frame `f`, exact, as [x, y] in 64-bit floats
## (Vector2 holds 32-bit floats and would round).
func nups_pos(id: String, f: int) -> Array:
	var b: String = run_scenario(id).nups[f]
	return [Runner.from_bits(b.substr(0, 16)), Runner.from_bits(b.substr(16, 16))]


func near2(a: Array, x: float, y: float, tol := 1e-6) -> bool:
	return absf(a[0] - x) < tol and absf(a[1] - y) < tol


func gap(a: Array, b: Array) -> float:
	return Rules.hypot(a[0] - b[0], a[1] - b[1])


func notify(text: String) -> String:
	return "notify:" + text


func test_meteor_lands_after_55_seconds_or_on_day_two() -> bool:
	# game.js:509: time > 55 or day > 1, then a 1.5 s fall (game.js:512).
	check(mine_with("meteor_after_55s", notify(Rules.MSG_METEOR)) == [30], "from 54.5 s the meteor lands on frame 30, the first frame past 55 s")
	check(not mine_at("meteor_after_55s", 20).meteor and mine_at("meteor_after_55s", 30).meteor, "not landed at f20, landed at f30")
	check(mine_ev("meteor_after_55s", 30) == [notify(Rules.MSG_METEOR), "save"], "the landing toast, then a save")
	check(mine_with("meteor_after_55s", "sound:crystal") == [120], "the crystal sound plays 90 frames (1.5 s) after landing")
	check(mine_with("meteor_day_two", notify(Rules.MSG_METEOR)) == [0], "on day 2 the meteor lands on the first frame")
	check(mine_with("meteor_day_two", "sound:crystal") == [90], "and the sound comes 1.5 s later")
	check(mine_with("meteor_after_defeat_morning", notify(Rules.MSG_MORNING)) == [168], "a defeat on day 1 ends in the morning at f168")
	check(mine_with("meteor_after_defeat_morning", notify(Rules.MSG_METEOR)) == [169], "and the meteor lands on the next frame, day 2")
	var w := Runner.make_world({"player": [1300, 900], "aim": [1, 0], "time": 100}, golden.names, golden.item_ids)
	check(Rules.visible(w), "an ungreeted Nups is visible at the meteor outdoors once it has landed")
	w.state.meteorArrived = false
	check(not Rules.visible(w), "and not before the meteor")
	w.state.meteorArrived = true
	w.state.inCave = true
	check(not Rules.visible(w), "and not from inside a cave")
	return true


func test_greeting_range_reward_and_order() -> bool:
	check(mine_ev("greet_in_range", 5) == ["sound:alien", notify(Rules.MSG_FRIEND), "save"], "greeting: sound, friend toast, save, in that order")
	var g := mine_at("greet_in_range", 5)
	check(g.friend and g.following == true, "a greeted Nups is a friend and follows")
	check(g.star == Rules.GREET_STAR and g.xp == 0 and g.level == 2 and g.points == 1, "6 star metal and 35 XP: level 2, 1 point, 0 XP carried")
	check(nups_pos("greet_in_range", 5) == [1468.25, 894.0], "Nups starts at the meteor + (30, 30) and takes one 1.75 px step on the same frame")
	check(mine_with("greet_at_54_99", notify(Rules.MSG_FRIEND)) == [3], "54.99 px from Nups greets")
	check(mine_ev("greet_at_55", 3) == ["jump"] and not mine_at("greet_at_55", 11).friend, "55 px is out of range: E jumps")
	var name: String = golden.names.star
	check(mine_ev("greet_full_bag", 5) == [notify(Rules.MSG_BAG_FULL % name), "sound:alien", "save"], "full bag: the drop toast replaces the friend toast")
	var fb := mine_at("greet_full_bag", 5)
	check(fb.friend and fb.star == 0, "full bag: still a friend, no star metal in the bag")
	check(same_value(fb.drops, [["star", 6, 1430, 894, false, "forest", null, 600.083333333]]), "full bag: 6 star metal on the ground at Simm, gone after 600 s (%s)" % str(fb.drops))
	check(mine_with("greet_pad_a", notify(Rules.MSG_FRIEND)) == [5], "pad A greets")
	for id in ["greet_before_meteor", "greet_in_cave"]:
		check(mine_ev(id, 3) == ["jump"] and not mine_at(id, 11).friend, "%s: no greeting, E jumps" % id)
	check(mine_with("greet_in_menu", "sound:alien").is_empty() and not mine_at("greet_in_menu", 11).friend, "no greeting with a menu open")
	check(nups_pos("greet_then_walk", 239) == [1592.5, 894.0], "after the greeting Nups follows Simm east")
	return true


func test_commands_range_scene_and_guards() -> bool:
	check(mine_with("command_not_friend", notify(Rules.MSG_FIND_FIRST)) == [3, 8], "before the greeting T and pad B say to find Nups first")
	check(mine_with("command_not_friend", "save").is_empty(), "and do not save")
	check(mine_ev("command_call_94_99", 5) == ["sound:alien", notify(Rules.MSG_COME), "save"], "94.99 px: Nups comes along")
	check(mine_ev("command_call_94_99", 30) == [notify(Rules.MSG_WAIT), "save"], "T again: Nups waits")
	check(mine_ev("command_call_at_95", 3) == [notify(Rules.MSG_TOO_FAR), "save"] and mine_at("command_call_at_95", 3).following == false, "95 px is too far, and the refusal still saves")
	check(mine_ev("command_other_scene", 3) == [notify(Rules.MSG_TOO_FAR), "save"], "Nups outdoors cannot be called from a cave, however close")
	var said := []
	for m in [Rules.MSG_WAIT, Rules.MSG_COME, Rules.MSG_TOO_FAR]:
		said.append_array(mine_with("command_guards", notify(m)))
	check(said == [200], "a key repeat, T in a menu and T during the defeat do nothing; T after the morning works (%s)" % str(said))
	check(mine_ev("command_guards", 200) == [notify(Rules.MSG_WAIT), "save"], "the T after the morning makes Nups wait")
	return true


func test_pad_b_order_and_build_mode() -> bool:
	check(mine_at("pad_b_build_then_command", 5).build == "fire", "build mode on at f5")
	check(mine_at("pad_b_build_then_command", 15).build == null and mine_at("pad_b_build_then_command", 15).following == true, "the first B leaves build mode and does not command")
	check(mine_ev("pad_b_build_then_command", 20) == [notify(Rules.MSG_WAIT), "save"], "the second B commands Nups")
	check(mine_ev("pad_b_build_then_command", 35) == ["sound:alien", notify(Rules.MSG_COME), "save"] and mine_at("pad_b_build_then_command", 35).build == "fire", "T in build mode commands and keeps build mode")
	check(mine_at("pad_b_closes_menu", 15).paused == false and mine_at("pad_b_closes_menu", 15).following == true, "B with a menu open closes it and does not command")
	check(mine_ev("pad_b_closes_menu", 20) == [notify(Rules.MSG_WAIT), "save"], "the next B commands")
	check(mine_with("pad_b_held", notify(Rules.MSG_WAIT)) == [5] and mine_with("pad_b_held", notify(Rules.MSG_COME)).is_empty(), "B held for 60 frames commands once")
	return true


func test_following_step_stop_and_frame_rates() -> bool:
	var still := true
	for f in 20:
		still = still and nups_pos("follow_stop_at_10", f) == [954.0, 992.0]
	check(still, "exactly 10 px behind the aim point Nups does not move")
	var moved := []
	for f in 20:
		if f == 0 or nups_pos("follow_stop_at_10_1", f) != nups_pos("follow_stop_at_10_1", f - 1):
			moved.append(f)
	check(moved == [0] and nups_pos("follow_stop_at_10_1", 19) == [955.65, 992.0], "at 10.1 px it takes one 1.75 px step and stops")
	var ends := {"follow_walk_60fps": [299, 1201.992999159, 1059.00683043, 60], "follow_walk_30fps": [149, 1201.997438027, 1061.506589306, 30],
		"follow_walk_144fps": [719, 1201.993007867, 1059.145502824, 144]}
	for id in ends:
		var e: Array = ends[id]
		check(near2(nups_pos(id, e[0]), e[1], e[2]), "%s: the same walk ends with Nups at (%.3f, %.3f)" % [id, e[1], e[2]])
		var biggest := 0.0
		for f in range(1, int(e[0]) + 1):
			biggest = maxf(biggest, gap(nups_pos(id, f), nups_pos(id, f - 1)))
		check(biggest <= Rules.FOLLOW_SPEED / float(e[3]) + 1e-9, "%s: Nups moves at most 105 px per second (%.6f per frame)" % [id, biggest])
	check(nups_pos("follow_speed_effect", 419) == [1427.75, 992.0], "Nups keeps 105 px/s while Simm runs at 157.5 px/s")
	check(near2(nups_pos("follow_aim_orbit_pad", 239), 976.86175519, 1004.394098807), "the right stick moves the aim point and Nups goes behind it")
	return true


func test_following_blocked_by_water_and_pillar() -> bool:
	check(nups_pos("follow_stuck_at_pond", 89)[1] == 1280.75, "Nups stops at the pond's edge and cannot cross it")
	check(mine_ev("follow_stuck_at_pond", 90) == [notify(Rules.MSG_WAIT), "save"], "T makes the stuck Nups wait")
	check(mine_ev("follow_stuck_at_pond", 120) == [notify(Rules.MSG_TOO_FAR), "save"], "and it cannot be called back from across the pond")
	check(near2(nups_pos("follow_slides_round_pond", 399), 1863.94601557, 1057.346243434), "Nups slides along the pond edge one axis at a time")
	check(near2(nups_pos("follow_cave_pillar", 299), 1108.496895923, 873.720609588), "in a cave the pillar blocks Nups the same way")
	return true


func test_boat_and_house_freeze_nups() -> bool:
	var frozen := true
	for f in range(10, 350):
		frozen = frozen and nups_pos("boat_strands_nups", f) == [2502.0, 1000.0]
	check(frozen, "while Simm is in the boat Nups stays on the shore (the sea blocks it)")
	check(mine_ev("boat_strands_nups", 150) == [notify(Rules.MSG_WAIT), "save"], "T from the boat makes Nups wait")
	check(mine_ev("boat_strands_nups", 170) == [notify(Rules.MSG_TOO_FAR), "save"], "T from 98 px away is too far")
	check(mine_ev("boat_strands_nups", 335) == ["sound:alien", notify(Rules.MSG_COME), "save"], "T from the boat close to the shore calls Nups")
	check(nups_pos("boat_strands_nups", 449) != [2502.0, 1000.0], "after landing Nups follows again")
	check(nups_pos("house_freezes_follow", 30) == nups_pos("house_freezes_follow", 119), "Nups does not move while Simm is in a house")
	check(nups_pos("house_freezes_follow", 120) != nups_pos("house_freezes_follow", 119), "and moves on the frame Simm leaves")
	check(mine_ev("house_command_in_room", 40) == [notify(Rules.MSG_WAIT), "save"], "T in the room makes a following Nups wait")
	check(mine_ev("house_command_in_room", 70) == [notify(Rules.MSG_TOO_FAR), "save"], "T in the room cannot call it back")
	return true


func test_scene_changes_take_a_following_nups() -> bool:
	var w := Runner.make_world({"player": [2080, 976], "aim": [1, 0], "time": 100, "alien": {"x": 2115, "y": 996, "following": true}}, golden.names, golden.item_ids)
	Rules.enter_cave(w)
	check(w.state.alien.x == w.state.player.x + 35 and w.state.alien.y == w.state.player.y + 20 and w.state.alien.inCave, "entering a cave puts a following Nups at Simm + (35, 20)")
	Rules.exit_cave(w)
	check(w.state.alien.x == w.state.player.x + 35 and w.state.alien.y == w.state.player.y + 20 and not w.state.alien.inCave, "and so does leaving it")
	w.state.alienFollowing = false
	var before: Dictionary = w.state.alien.duplicate()
	Rules.enter_cave(w)
	check(w.state.alien == before, "a waiting Nups stays where it is")
	check(nups_pos("cave_waiting_outside", 49) == [2150.0, 1000.0], "cave_waiting_outside: Nups waits outdoors while Simm is in the cave")
	check(mine_ev("cave_waiting_outside", 20) == [notify(Rules.MSG_TOO_FAR), "save"], "and cannot be called from the cave")
	check(mine_ev("cave_waiting_outside", 50) == ["sound:alien", notify(Rules.MSG_COME), "save"], "it comes once Simm is back outdoors")
	var v := mine_at("cave_volcano_confusion", 60)
	check(near2(nups_pos("cave_volcano_confusion", 60), 4257.332032532, 3651.470486518) and not v.alien[2], "leaving the volcano cave puts Nups at the volcano exit (N6)")
	check(mine_at("cave_volcano_confusion", 30).caveKind == "volcano", "the cave was the volcano one")
	return true


func test_defeat_and_morning() -> bool:
	var r := mine_at("defeat_following_in_cave", 70)
	check(same_value(r.alien, [1027, 1012, false]) and r.inCave == false and r.caveKind == "forest", "restore at 1 s: a following Nups comes to camp, Simm + (35, 20); caveKind stays")
	check(mine_with("defeat_following_in_cave", notify(Rules.MSG_MORNING)) == [173], "the morning toast at 2.7 s")
	var q := mine_at("defeat_waiting_in_cave", 70)
	check(same_value(q.alien, [1059, 900, true]), "a waiting Nups stays in the cave")
	check(mine_ev("defeat_waiting_in_cave", 200) == [notify(Rules.MSG_TOO_FAR), "save"], "and cannot be called from camp")
	return true


func test_nest_work_periods_and_batches() -> bool:
	var cases := {"nest_star0_60fps": [[2100], [2]], "nest_star1_144fps": [[3360], [2]], "nest_star2_20fps": [[349, 699], [2, 4]],
		"nest_star3_helper_30fps": [[420, 841], [4, 8]]}
	for id in cases:
		var batches: Array = cases[id][0]
		check(mine_with(id, notify(Rules.MSG_NEST)) == batches, "%s: berries on frames %s" % [id, str(batches)])
		for i in batches.size():
			var b := mine_at(id, batches[i])
			check(b.berries == cases[id][1][i] and near(b.work, 0), "%s: %d berries in the bag and the work counter back to 0" % [id, cases[id][1][i]])
	# 35 / (1 + star * 0.5) s: 2101 frames at 60 fps is 35.0167 s, the first frame at or past 35 s.
	check(Rules.NEST_PERIOD / (1 + 3 * Rules.NEST_STAR_STEP) == 14.0, "star rank 3: one batch every 14 s")
	check(near(mine_at("nest_star3_helper_30fps", 300).work, 10.033333333), "the counter carries the frame overshoot until the batch")
	return true


func test_nest_work_edges_and_full_bag() -> bool:
	check(near(mine_at("nest_edge_120", 29).work, 0), "exactly 120 px from the nest centre: no work")
	check(near(mine_at("nest_edge_119_99", 29).work, 0.5), "119.99 px: work counts")
	check(near(mine_at("nest_following_no_work", 59).work, 0), "a following Nups beside a nest does not work")
	check(near(mine_at("nest_waiting_in_cave_no_work", 59).work, 0), "a Nups waiting in a cave does not work")
	var name: String = golden.names.berries
	check(mine_ev("nest_full_bag_simm_in_cave", 839) == [notify(Rules.MSG_BAG_FULL % name)], "full bag: the drop toast, even with Simm in a cave")
	var d := mine_at("nest_full_bag_simm_in_cave", 839)
	check(same_value(d.drops, [["berries", 2, 1100, 900, true, "forest", null, 614]]), "the berries drop at Nups but marked inside the cave Simm is in (%s)" % str(d.drops))
	return true


func test_nest_work_through_pauses_and_reload() -> bool:
	check(mine_with("nest_pauses", notify(Rules.MSG_NEST)) == [1243], "menu, house and defeat stop the counter: batch at f1243, 404 frames after f839")
	check(near(mine_at("nest_pauses", 120).work, 1) and near(mine_at("nest_pauses", 300).work, 2), "the counter does not move in the menu or the house")
	check(near(mine_at("nest_pauses", 480).work, 3), "nor during the defeat")
	check(mine_ev("nest_save_reload", 300) == ["save", notify(Rules.MSG_WELCOME_BACK)], "save, then the reload greets Simm")
	check(near(mine_at("nest_save_reload", 300).work, 5.016666667), "the counter survives the reload")
	check(mine_with("nest_save_reload", notify(Rules.MSG_NEST)) == [839], "and the batch comes on the same frame as without one")
	return true


func test_load_defaults() -> bool:
	check(mine_at("load_missing_following", 10).following == true, "a save without alienFollowing loads as following")
	check(nups_pos("load_missing_following", 199) == [972.75, 992.0], "and Nups walks back to Simm")
	check(same_value(mine_at("load_missing_alien", 10).alien, [1027, 1017, false]), "a friend without a Nups record gets one at Simm + (35, 25)")
	check(same_value(mine_at("load_missing_alien_in_cave", 10).alien, [1059, 905, true]), "in a cave, inside the cave")
	check(same_value(mine_at("load_waiting_in_cave", 10).alien, [1027, 1012, true]), "a Nups waiting in a cave stays there through a reload")
	check(mine_ev("load_waiting_in_cave", 20) == [notify(Rules.MSG_TOO_FAR), "save"], "and is too far from Simm outdoors")
	return true


func test_slowed_ranges() -> bool:
	var w := Runner.make_world({"player": [992, 992], "aim": [1, 0], "time": 100, "alien": {"x": 1000, "y": 1000, "following": true}}, golden.names, golden.item_ids)
	check(Rules.slowed(w, {"x": 1099.99, "y": 1000.0}), "an enemy 99.99 px from Nups is slowed")
	check(not Rules.slowed(w, {"x": 1100.0, "y": 1000.0}), "100 px is not")
	w.state.skills.frost = 1
	check(Rules.slowed(w, {"x": 1159.99, "y": 1000.0}) and not Rules.slowed(w, {"x": 1160.0, "y": 1000.0}), "Tahe-udu: 160 px")
	w.state.alienFollowing = false
	check(not Rules.slowed(w, {"x": 1001.0, "y": 1000.0}), "a waiting Nups slows nothing")
	w.state.alienFollowing = true
	w.state.inCave = true
	check(not Rules.slowed(w, {"x": 1001.0, "y": 1000.0}), "nor one in another scene")
	return true


func test_module_save_round_trip() -> bool:
	var w := Runner.make_world({"player": [992.123456789, 992], "aim": [1, 0], "time": 100, "alien": {"x": 1100.987654321, "y": 900, "following": false}, "nests": [[34, 31]]}, golden.names, golden.item_ids)
	w.state.alienWork = 3.0 + 1.0 / 3.0
	Rules.save(w)
	var keep: Dictionary = w.state.alien.duplicate()
	w.state.alien.x = 0.0
	w.state.alienWork = 0
	Rules.reload_page(w)
	check(w.state.alien.x == keep.x and w.state.alien.y == keep.y, "the save keeps Nups's position to the bit")
	check(w.state.alienWork == 3.0 + 1.0 / 3.0, "and the nest counter to the bit")
	check(w.state.alienFollowing == false and w.started and w.log.has(notify(Rules.MSG_WELCOME_BACK)), "following stays false; the reload starts the game with the welcome toast")
	return true


# ---------------------------------------------------------------- the demo scene

const CODE_TO_KEY := {"KeyW": KEY_W, "KeyA": KEY_A, "KeyS": KEY_S, "KeyD": KEY_D, "ArrowUp": KEY_UP, "ArrowDown": KEY_DOWN,
	"ArrowLeft": KEY_LEFT, "ArrowRight": KEY_RIGHT, "KeyE": KEY_E, "KeyT": KEY_T, "KeyB": KEY_B, "Escape": KEY_ESCAPE}
const STD_TO_GODOT := {0: JOY_BUTTON_A, 1: JOY_BUTTON_B, 2: JOY_BUTTON_X, 3: JOY_BUTTON_Y, 4: JOY_BUTTON_LEFT_SHOULDER,
	5: JOY_BUTTON_RIGHT_SHOULDER, 8: JOY_BUTTON_BACK, 9: JOY_BUTTON_START}
const STD_TRIGGERS := {6: JOY_AXIS_TRIGGER_LEFT, 7: JOY_AXIS_TRIGGER_RIGHT}
## Scenarios with events the demo has no input for (board, land, forget_*).
const NOT_ROUTED := ["boat_strands_nups", "load_missing_following", "load_missing_alien", "load_missing_alien_in_cave"]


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


func tap(code: int) -> Array:
	return [key_event(code, true), key_event(code, false)]


## One scenario event as the Godot events a player would cause. `pad` holds the
## previous pad state so only changes become events, as a device sends them.
func godot_events(ev: Dictionary, pad: Dictionary) -> Array:
	var out := []
	match str(ev.do):
		"keydown":
			out.append(key_event(CODE_TO_KEY[ev.code], true, bool(ev.get("repeat", false))))
		"keyup":
			out.append(key_event(CODE_TO_KEY[ev.code], false))
		"menu", "close":
			out.append_array(tap(KEY_ESCAPE))
		"save":
			out.append_array(tap(KEY_F5))
		"reload":
			out.append_array(tap(KEY_F9))
		"hurt":
			out.append_array(tap(KEY_F10))
		"take":
			out.append_array(tap(KEY_DELETE))
		"build":
			out.append_array(tap(KEY_TAB))
		"enter_cave":
			out.append_array(tap(KEY_F7 if ev.get("kind", "forest") == "volcano" else KEY_F6))
		"exit_cave":
			out.append_array(tap(KEY_F6))
		"enter_house", "leave_house":
			out.append_array(tap(KEY_F8))
		"pad":
			var now := []
			for b in ev.buttons:
				now.append(int(b))
			for b in pad.buttons:
				if not now.has(b):
					out.append(motion_event(STD_TRIGGERS[b], 0.0) if STD_TRIGGERS.has(b) else button_event(STD_TO_GODOT[b], false))
			for b in now:
				if not pad.buttons.has(b):
					out.append(motion_event(STD_TRIGGERS[b], 1.0) if STD_TRIGGERS.has(b) else button_event(STD_TO_GODOT[b], true))
			for i in 4:
				if float(ev.axes[i]) != float(pad.axes[i]):
					out.append(motion_event([JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y, JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y][i], float(ev.axes[i])))
			pad.buttons = now
			pad.axes = [float(ev.axes[0]), float(ev.axes[1]), float(ev.axes[2]), float(ev.axes[3])]
		_:
			out.append(null)
	return out


func feed(s: Node, e) -> void:
	check(e is InputEvent and s.handle_event(e), "the demo takes %s" % (e.as_text() if e is InputEvent else str(e)))


## Whether every pad axis value in a scenario survives Godot's 32-bit axis value.
func axes_exact(sc: Dictionary) -> bool:
	for ev in sc.events:
		if ev.do == "pad":
			for a in ev.axes:
				if PackedFloat32Array([float(a)])[0] != float(a):
					return false
	return true


## A world at the camp morning spot with nothing in reach, for direct checks.
func camp_world(extra := {}) -> Dictionary:
	var setup := {"player": [992, 992], "aim": [1, 0], "time": 100}
	setup.merge(extra, true)
	return Runner.make_world(setup, golden.names, golden.item_ids)


func drop_at(x: float, y: float, id := "wood") -> Dictionary:
	return {"id": id, "amount": 1, "x": x, "y": y, "inCave": false, "caveKind": "forest", "room": null, "level": 0, "expires": 99999.0}


func test_targets_score_and_lock() -> bool:
	# game.js:356-358: score = d - 4 * dot(aim), lower wins; the held target stays while at most 2 worse.
	var w := camp_world()
	check(Rules.get_target(w) == null and w.target_lock == null, "nothing in reach at the morning spot: no target, no lock")
	var a := drop_at(1012, 992)    # 20 px along the aim: score 16
	var b := drop_at(992, 1009.5)  # 17.5 px across it: score 17.5
	w.state.drops = [a, b]
	var t = Rules.get_target(w)
	check(t != null and is_same(t.ref, a) and t.score == 16.0, "the drop ahead wins on aim: score 16 against 17.5")
	b.y = 1007.0                   # 15: best by 1, inside the margin
	check(is_same(Rules.get_target(w).ref, a), "the locked drop stays while the other scores 1 better")
	b.y = 1006.0                   # 14: best by exactly 2
	check(is_same(Rules.get_target(w).ref, a), "and at exactly 2 better (the margin is inclusive)")
	b.y = 1005.5                   # 13.5: best by 2.5
	check(is_same(Rules.get_target(w).ref, b) and is_same(w.target_lock.ref, b), "at 2.5 better the target and the lock move")
	# The tool bonus (18) counts only when nothing to talk to is in reach.
	w = camp_world({"resources": [["wood", 1022, 992]]})
	w.state.drops = [drop_at(992, 1012)]
	check(Rules.get_target(w).kind == "drop", "with the hand: a drop 20 px across (20) beats a tree 30 px ahead (26)")
	w.tool = 1
	w.target_lock = null
	check(Rules.get_target(w).kind == "resource", "with the axe the tree scores 26 - 18 = 8 and wins")
	w.state.player = {"x": 1120.0, "y": 990.0, "face": 1, "walk": 0}
	w.resources[0].x = 1150.0
	w.resources[0].y = 990.0
	w.state.drops = []
	w.target_lock = null
	check(Rules.get_target(w).kind == "npc", "beside Bronkings the tree loses the bonus and takes the 8 penalty: 34 against 30")
	# Interact goes where the target is; pressing E moves the lock like the HUD does.
	w = camp_world()
	w.state.drops = [drop_at(1012, 992)]
	w.state.inventory.wood = 0
	Rules.interact(w)
	check(w.state.drops.is_empty() and w.state.inventory.wood == 1 and w.log.has(notify(Rules.MSG_PICKED_UP)), "E on a drop picks it up with its toast")
	w.log.clear()
	w.state.drops = [drop_at(1012, 992)]
	w.state.inventory.wood = 400
	Rules.interact(w)
	check(w.state.drops.size() == 1 and w.state.inventory.wood == 400 and w.log == [notify(Rules.MSG_BAG_FULL_SHORT)], "with all 20 slots full the drop stays and the short bag-full toast shows")
	# game.js:493: the HUD refresh runs on the frame the defeat starts and on every defeat frame.
	w = camp_world({"player": [1120, 990]})
	w.state.health = 0
	Rules.step(w, 1.0 / 60.0)
	check(w.death != null and w.target != null and w.target.kind == "npc", "the frame the defeat starts still refreshes the target")
	w.target = null
	Rules.step(w, 1.0 / 60.0)
	check(w.target != null and w.target.kind == "npc", "and so does each defeat frame")
	w = camp_world({"player": [1120, 990]})
	Rules.open_modal(w, "pause")
	Rules.step(w, 1.0 / 60.0)
	check(w.target == null, "a paused frame does not run update(), so the target is not refreshed")
	return true


func test_codex_cases_90eeba8() -> bool:
	# A command while an NPC or a resource is in reach (alienCommand never asks for a target).
	var id := "command_beside_npc_and_tree"
	check(mine_at(id, 0).target == ["npc", 1120.0, 960.0], "beside Bronkings and a tree the HUD target is Bronkings")
	check(mine_ev(id, 10) == [notify(Rules.MSG_WAIT), "save"] and mine_at(id, 10).following == false, "T makes Nups wait with Bronkings in reach")
	check(mine_ev(id, 20) == ["sound:alien", notify(Rules.MSG_COME), "save"] and mine_at(id, 20).following == true, "pad B calls it back")
	check(mine_ev(id, 40) == ["menu:npc"] and mine_at(id, 40).menu == "npc", "E talks to Bronkings, not to the tree")
	check(mine_ev(id, 50) == [] and mine_at(id, 50).following == true, "T in the NPC menu does nothing")
	check(mine_at(id, 60).menu == null and mine_ev(id, 70) == [notify(Rules.MSG_WAIT), "save"], "after Esc T works again")
	id = "command_during_collect_cooldown"
	check(mine_with(id, "collect:") == [10, 40, 60], "with the axe E chops at f10, f40 and pad A at f60; E at f14 and pad A at f50 fall in the 0.28 s cooldown")
	check(mine_at(id, 10).cool == Runner.r9(0.28 - 1.0 / 60.0), "the cooldown starts at 0.28 s")
	check(mine_ev(id, 12) == [notify(Rules.MSG_WAIT), "save"] and mine_ev(id, 16) == ["sound:alien", notify(Rules.MSG_COME), "save"], "T commands Nups during the cooldown")
	check(mine_ev(id, 70) == [notify(Rules.MSG_WAIT), "save"], "and pad B does too")
	id = "greet_loses_to_drop"
	check(mine_at(id, 0).target[0] == "drop" and mine_ev(id, 10) == [notify(Rules.MSG_PICKED_UP), "save"], "a drop 10 px away beats the greeting: the first E picks it up")
	check(not mine_at(id, 10).friend and mine_at(id, 10).target[0] == "alien", "no greeting yet; the HUD now offers Nups")
	check(mine_at(id, 20).friend and mine_ev(id, 20)[1] == notify(Rules.MSG_FRIEND), "the second E greets")
	# Menu interruption.
	id = "follow_npc_menu_mid_walk"
	var r := run_scenario(id)
	var x30 := Runner.from_bits(r.path[30][0].substr(0, 16))
	check(x30 == 1102.5 and mine_ev(id, 30) == ["menu:npc"], "walking right, E opens Bronkings' menu at x 1102.5")
	check(Runner.from_bits(r.path[169][0].substr(0, 16)) == x30, "Simm does not move again until D is pressed anew, although D was down until f150")
	check(nups_pos(id, 30) == nups_pos(id, 169), "Nups stops with the menu and stays 8.75 px from its spot")
	check(Runner.from_bits(r.path[229][0].substr(0, 16)) > x30 + 100, "the fresh D walks on")
	id = "follow_pause_menu_mid_walk"
	r = run_scenario(id)
	check(mine_at(id, 40).menu == "pause" and mine_ev(id, 50) == [] and mine_at(id, 50).following == true, "Esc pauses the walk; T in the pause menu does nothing")
	check(nups_pos(id, 40) == nups_pos(id, 79) and Runner.from_bits(r.path[40][0].substr(0, 16)) == Runner.from_bits(r.path[169][0].substr(0, 16)), "Simm and Nups freeze in the menu and Simm stays after it")
	# Nest output with a full bag.
	id = "nest_full_bag_outdoors_pickup"
	var berries_name: String = golden.names.berries
	check(mine_ev(id, 279) == [notify(Rules.MSG_BAG_FULL % berries_name)], "the batch with a full bag: the drop toast and no Nups toast")
	check(mine_at(id, 279).drops == [["berries", 2, 1100.0, 900.0, false, "forest", null, Runner.r9(mine_at(id, 279).drops[0][7])]], "2 berries lie at Nups (1100, 900), outside")
	check(mine_at(id, 279).target == ["drop", 1100.0, 900.0], "and Simm's E now points at them")
	check(mine_ev(id, 290) == [notify(Rules.MSG_BAG_FULL_SHORT)], "E with the bag still full says so and leaves them")
	check(mine_ev(id, 300) == [notify(Rules.MSG_PICKED_UP), "save"] and mine_at(id, 300).berries == 2, "after one slot is freed E picks them up")
	check(mine_ev(id, 559) == [notify(Rules.MSG_NEST)] and mine_at(id, 559).berries == 4, "the next batch goes into the bag with the Nups toast")
	# A return after defeat.
	id = "defeat_then_back_into_cave"
	check(mine_at(id, 173).alien == [1059.0, 900.0, true] and mine_at(id, 173).following == false, "after the morning Nups still waits in the cave")
	check(mine_ev(id, 190) == [notify(Rules.MSG_TOO_FAR), "save"], "T at the camp is too far")
	check(mine_ev(id, 210) == ["sound:alien", notify(Rules.MSG_COME), "save"], "back in the cave T calls it from 40 px")
	var out := nups_pos(id, 240)
	check(not mine_at(id, 240).alien[2] and gap(out, [2115.0, 996.0]) <= 1.75 + 1e-9, "leaving the cave brings it out at the mouth + (35, 20), one step taken")
	id = "defeat_then_walk_back"
	check(nups_pos(id, 10) == [1330.0, 992.0] and nups_pos(id, 389) == [1330.0, 992.0], "a waiting Nups outside does not move through the defeat and the walk back")
	check(mine_ev(id, 190) == [notify(Rules.MSG_TOO_FAR), "save"] and mine_ev(id, 390) == ["sound:alien", notify(Rules.MSG_COME), "save"], "T from the camp is too far; T beside it calls it")
	check(mine_at(id, 270).target == ["npc", 1120.0, 960.0], "on the way back Bronkings is the E target while in reach")
	return true


## Every candidate range from game.js:363-375 at its edge (strict: range - 0.01 is in, the range is out),
## and what E does there.
func test_target_ranges_and_actions() -> bool:
	var cases := [
		["bench", [1027 + 46, 928], false], ["campRest", [937 + 35, 934], false], ["cave", [2080 + 58, 928], false],
		["volcano", [4224 + 60, 3584], false], ["npc", [1280 + 44, 832], false], ["exit", [1024 + 48, 928], true],
		["crystal", [1792 + 48, 384], true],
	]
	for c in cases:
		var setup := {"player": [float(c[1][0]) - 0.01, float(c[1][1])], "aim": [1, 0], "time": 100}
		if c[2]:
			setup["scene"] = "cave"
		var w := Runner.make_world(setup, golden.names, golden.item_ids)
		var t = Rules.get_target(w)
		check(t != null and t.kind == c[0], "%s is offered 0.01 px inside its range" % c[0])
		w.state.player.x = float(c[1][0])
		check(Rules.get_target(w) == null, "%s is not offered at its range" % c[0])
	var w := camp_world({"player": [600, 600]})
	w.state.drops = [drop_at(640, 600)]
	w.resources.append({"type": "wood", "x": 645.0, "y": 600.0, "alive": true, "inCave": false})
	check(Rules.get_target(w) == null, "a drop at 40 px and a tree at 45 px are out of reach")
	w.state.player.x = 600.01
	check(Rules.get_target(w) != null and Rules.get_target(w).kind == "drop", "0.01 px closer both are in and the nearer drop wins (35.99 against 40.99)")
	w.state.drops = []
	check(Rules.get_target(w) != null and Rules.get_target(w).kind == "resource", "without the drop the tree is the target")
	# What E does at each.
	w = camp_world({"player": [1027 + 40, 928]})
	Rules.interact(w)
	check(w.menu_kind == "craft", "E at the workbench opens the craft menu")
	w = camp_world({"player": [937 - 30, 934]})
	Rules.interact(w)
	check(w.log == ["rest"], "E at the camp rest spot logs rest (sleepUntilMorning is GAME-005)")
	w = camp_world({"player": [2080 + 50, 928]})
	w.state.tools = ["hand", "axe", "pickaxe"]
	Rules.interact(w)
	check(not w.state.inCave and w.log == [notify(Rules.MSG_NEED_TOOLS)], "the cave mouth without a torch: the tools toast")
	w.state.tools.append("torch")
	Rules.interact(w)
	check(w.state.inCave and w.state.caveKind == "forest", "with pickaxe and torch E goes in")
	w = camp_world({"player": [4224 + 50, 3584]})
	Rules.interact(w)
	check(w.state.inCave and w.state.caveKind == "volcano", "E at the volcano goes into the volcano cave")
	w = camp_world({"player": [1792 + 40, 384], "scene": "cave"})
	Rules.interact(w)
	check(w.state.crystalFound and w.state.inventory.crystal == 3 and w.log.has(notify(Rules.MSG_CRYSTAL)), "E at the forest crystal: found, 3 crystals, its toast")
	check(w.state.level == 2 and w.state.xp == 55 - 35 and w.state.points == 1, "and 55 XP: level 2 with 20 carried")
	w = camp_world({"player": [1024 + 40, 928], "scene": "cave"})
	Rules.interact(w)
	check(not w.state.inCave and w.state.player.x == float(Rules.CAVE.x), "E at the cave exit leaves by the forest cave mouth")
	return true


## Edges no scenario reaches. Each one was a surviving mutant in round 1 or 2.
func test_direct_edges() -> bool:
	# game.js:509 is strict: time 55.0 exactly is not yet.
	var w := camp_world({"time": 54.0, "meteorArrived": false})
	Rules.step(w, 1.0)
	check(w.state.time == 55.0 and not w.state.meteorArrived, "at exactly 55 s the meteor has not landed")
	Rules.step(w, 0.5)
	check(w.state.meteorArrived, "at 55.5 s it has")
	# game.js:380: interact() itself refuses in a menu, whatever calls it.
	w = camp_world({"player": [1440, 894]})
	Rules.open_modal(w, "pause")
	Rules.interact(w)
	check(not w.state.alienFriend, "interact() in a menu does not greet")
	# game.js:476: the step is min(distance, 105 * dt), so a long frame does not overshoot.
	w = camp_world({"alien": {"x": 944, "y": 992, "following": true}})
	Rules.update_alien(w, 0.5)
	check(w.state.alien.x == 964.0 and w.state.alien.y == 992.0, "a 0.5 s frame takes Nups exactly to its spot 20 px on, not 52.5 px")
	# game.js:476: a following Nups in the other scene does not move.
	w = camp_world({"alien": {"x": 900, "y": 992, "following": true, "scene": "cave"}})
	Rules.update_alien(w, 1.0 / 60.0)
	check(w.state.alien.x == 900.0, "a following Nups recorded in the cave does not walk while Simm is outside")
	# game.js:476: work >= period pays.
	w = camp_world({"alien": {"x": 1100, "y": 900, "following": false}, "nests": [[34, 31]]})
	w.state.alienWork = 34.5
	Rules.update_alien(w, 0.5)
	check(w.state.inventory.berries == 2 and w.state.alienWork == 0, "work reaching exactly 35 s pays a batch")
	# game.js:40: alienFollowing ?? true also turns a saved null into true.
	w = camp_world({"alien": {"x": 1300, "y": 992, "following": false}})
	w.state.alienFollowing = null
	Rules.save(w)
	Rules.reload_page(w)
	check(w.state.alienFollowing == true, "a saved null alienFollowing loads as following")
	# game.js:72: entering a house leaves the boat.
	w = camp_world()
	w.state.boatId = "boat-1"
	Rules.enter_house(w, "test-room", {"x": 1032, "y": 1018})
	check(w.state.boatId == null, "entering a house clears boatId")
	# Round 2: a page load starts with no target lock (targetLock is module scope, game.js:127;
	# the recorder's reload sets it to null).
	w = camp_world({"player": [1430, 894]})
	var greet = Rules.get_target(w)
	check(greet != null and greet.kind == "alien" and greet.score == 36.0, "the greeting point 40 px ahead scores 36")
	w.state.drops = [drop_at(1468.5, 894)]
	check(Rules.get_target(w).kind == "alien", "a drop scoring 34.5 does not take the lock from the greeting point")
	Rules.save(w)
	Rules.reload_page(w)
	check(w.target_lock == null, "a reload clears the lock")
	var after = Rules.get_target(w)
	check(after != null and after.kind == "drop", "with no lock after the reload the drop wins")
	return true


## Every scenario the demo has input for, played through Godot input events: the
## demo walks Simm itself, so Simm, the aim and Nups are compared with the browser
## on every frame, and the logs and snapshots on every recorded frame.
func test_scene_routes_match_browser() -> bool:
	var routed := 0
	var compared := 0
	for sc in scenarios.scenarios:
		if NOT_ROUTED.has(sc.id):
			continue
		routed += 1
		var g := golden_result(sc.id)
		var gframes := {}
		for x in g.frames:
			gframes[int(x.f)] = x
		var path := Runner.expand_track(g.track, int(sc.frames))
		var exact := axes_exact(sc)
		var s := _scene()
		s.w = Runner.make_world(sc.setup, golden.names, golden.item_ids)
		var by_frame := {}
		for ev in sc.events:
			if not by_frame.has(int(ev.f)):
				by_frame[int(ev.f)] = []
			by_frame[int(ev.f)].append(ev)
		var pad := {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}
		var first_off := -1
		var first_bad := -1
		for f in int(sc.frames):
			for ev in by_frame.get(f, []):
				for e in godot_events(ev, pad):
					feed(s, e)
			s.tick(1.0 / float(sc.fps))
			var st: Dictionary = s.w.state
			var want: Array = path[f]
			var have := [Runner.to_bits(st.player.x) + Runner.to_bits(st.player.y), Runner.to_bits(s.w.aim.x) + Runner.to_bits(s.w.aim.y),
				Runner.to_bits(st.alien.x) + Runner.to_bits(st.alien.y) if st.get("alien", null) != null else ""]
			var same := have == want
			if not exact and not same:
				same = true
				for i in 3:
					if want[i] == "" or have[i] == "":
						same = same and want[i] == have[i]
						continue
					for k in 2:
						same = same and near(Runner.from_bits(have[i].substr(k * 16, 16)), Runner.from_bits(want[i].substr(k * 16, 16)))
			if not same and first_off == -1:
				first_off = f
			if gframes.has(f):
				compared += 1
				var mine := Runner.snapshot(s.w, f, s.last_events)
				var theirs: Dictionary = gframes[f].duplicate()
				var ev := []
				for line in theirs.ev:
					if not str(line).begins_with("input"):
						ev.append(line)
				theirs.ev = ev
				if theirs.room != null and mine.room != null:
					mine.room = theirs.room
				if not same_value(mine, theirs) and first_bad == -1:
					first_bad = f
					for k in theirs:
						if not same_value(mine.get(k), theirs[k]):
							printerr("    %s f%d %s: demo %s browser %s" % [sc.id, f, k, str(mine.get(k)), str(theirs[k])])
		check(first_off == -1, "%s: Simm, the aim and Nups equal the browser on every frame%s (first difference at f%d)" % [sc.id, "" if exact else " within 1e-6 (32-bit pad axes)", first_off])
		check(first_bad == -1, "%s: every recorded snapshot and log matches (first difference at f%d)" % [sc.id, first_bad])
		s.queue_free()
	check(routed == scenarios.scenarios.size() - NOT_ROUTED.size() and compared > 900, "%d scenarios routed through the demo, %d snapshots compared" % [routed, compared])
	return true


func run_frames(s: Node, n: int, dt := 1.0 / 60.0) -> void:
	for i in n:
		s.tick(dt)


func test_scene_keyboard_route() -> bool:
	var s := _scene()
	check(s.preset == 0 and not s.w.state.meteorArrived, "the demo opens on F1, before the meteor")
	run_frames(s, 330)
	check(s.w.state.meteorArrived and s.toast == Rules.MSG_METEOR and s.toast_english(s.toast) != "", "the meteor lands after 5 s with its toast and the English beside it")
	feed(s, key_event(KEY_D, true))
	run_frames(s, 90)
	feed(s, key_event(KEY_D, false))
	check(near(s.w.state.player.x, 1300 + 105.0 * 90 / 60.0, 1e-6), "D walks 105 px/s")
	for e in tap(KEY_E):
		feed(s, e)
	s.tick(1.0 / 60.0)
	check(s.w.state.alienFriend and s.toast == Rules.MSG_FRIEND, "E greets Nups")
	for e in tap(KEY_T):
		feed(s, e)
	s.tick(1.0 / 60.0)
	check(s.w.state.alienFollowing == false and s.toast == Rules.MSG_WAIT, "T makes Nups wait")
	for e in tap(KEY_T):
		feed(s, e)
	s.tick(1.0 / 60.0)
	check(s.w.state.alienFollowing == true and s.toast == Rules.MSG_COME, "T again calls it")
	feed(s, key_event(KEY_T, true, true))
	s.tick(1.0 / 60.0)
	check(s.w.state.alienFollowing == true, "a key repeat does nothing")
	for e in tap(KEY_B):
		feed(s, e)
	check(s.w.paused and s.w.menu_kind == "build", "B opens the build menu")
	feed(s, key_event(KEY_D, true))
	for e in tap(KEY_ESCAPE):
		feed(s, e)
	check(not s.w.paused, "Esc closes it")
	var x0: float = s.w.state.player.x
	run_frames(s, 60)
	check(near(s.w.state.player.x - x0, 105.0, 1e-6), "a key pressed while the menu was open is held afterwards, as in the browser")
	feed(s, key_event(KEY_D, false))
	feed(s, key_event(KEY_D, true))
	for e in tap(KEY_B):
		feed(s, e)
	for e in tap(KEY_ESCAPE):
		feed(s, e)
	x0 = s.w.state.player.x
	run_frames(s, 30)
	check(s.w.state.player.x == x0, "a key held when a menu opens is dropped, as in the browser")
	feed(s, key_event(KEY_D, false))
	feed(s, key_event(KEY_D, true))
	for e in tap(KEY_F5):
		feed(s, e)
	for e in tap(KEY_F9):
		feed(s, e)
	x0 = s.w.state.player.x
	run_frames(s, 30)
	check(s.w.state.player.x == x0, "F9 (a page load) drops held keys")
	feed(s, key_event(KEY_D, false))
	var shift := key_event(KEY_A, true)
	shift.ctrl_pressed = true
	feed(s, shift)
	x0 = s.w.state.player.x
	run_frames(s, 30)
	check(s.w.state.player.x == x0, "a key pressed with Ctrl is ignored")
	feed(s, key_event(KEY_A, false))
	check(not s.handle_event(key_event(KEY_Q, true)), "keys the demo does not use are passed on")
	s.queue_free()
	return true


func test_scene_pad_route() -> bool:
	var s := _scene()
	feed(s, key_event(KEY_F2, true))
	check(s.preset == 1 and s.w.state.alienFollowing, "F2: a following Nups")
	check(s.pad_state() == null, "no pad until one sends input")
	feed(s, button_event(JOY_BUTTON_B, true))
	s.tick(1.0 / 60.0)
	check(s.pad_state() != null and s.w.state.alienFollowing == false and s.toast == Rules.MSG_WAIT, "pad B makes Nups wait")
	run_frames(s, 30)
	check(s.w.state.alienFollowing == false, "holding B commands once")
	feed(s, button_event(JOY_BUTTON_B, false))
	s.tick(1.0 / 60.0)
	feed(s, button_event(JOY_BUTTON_B, true))
	s.tick(1.0 / 60.0)
	feed(s, button_event(JOY_BUTTON_B, false))
	check(s.w.state.alienFollowing == true and s.toast == Rules.MSG_COME, "the next B calls it")
	feed(s, button_event(JOY_BUTTON_Y, true))
	s.tick(1.0 / 60.0)
	feed(s, button_event(JOY_BUTTON_Y, false))
	check(s.w.paused and s.w.menu_kind == "build", "Y opens the build menu")
	feed(s, button_event(JOY_BUTTON_B, true))
	s.tick(1.0 / 60.0)
	feed(s, button_event(JOY_BUTTON_B, false))
	s.tick(1.0 / 60.0)
	check(not s.w.paused and s.w.state.alienFollowing == true, "B closes the menu and does not command")
	feed(s, motion_event(JOY_AXIS_RIGHT_Y, 1.0))
	s.tick(1.0 / 60.0)
	check(s.w.aim.x == 0.0 and s.w.aim.y == 1.0, "the right stick aims")
	var x0: float = s.w.state.player.x
	feed(s, motion_event(JOY_AXIS_LEFT_X, 1.0))
	run_frames(s, 60)
	check(near(s.w.state.player.x - x0, 105.0, 1e-6) and s.w.aim.y == 1.0, "the left stick walks 105 px/s and leaves the stick aim alone")
	feed(s, motion_event(JOY_AXIS_LEFT_X, 0.17))
	x0 = s.w.state.player.x
	run_frames(s, 10)
	check(s.w.state.player.x == x0, "the left stick dead zone is 0.18: 0.17 does not walk")
	feed(s, motion_event(JOY_AXIS_LEFT_X, 0.19))
	run_frames(s, 10)
	check(s.w.state.player.x > x0, "0.19 walks")
	feed(s, motion_event(JOY_AXIS_LEFT_X, 0.0))
	feed(s, motion_event(JOY_AXIS_RIGHT_Y, 0.0))
	feed(s, motion_event(JOY_AXIS_RIGHT_X, -0.21))
	s.tick(1.0 / 60.0)
	check(s.w.aim.x == -1.0 and s.w.aim.y == 0.0, "the right stick aims above 0.2")
	feed(s, motion_event(JOY_AXIS_RIGHT_X, 0.0))
	feed(s, motion_event(JOY_AXIS_RIGHT_Y, 0.19))
	s.tick(1.0 / 60.0)
	check(s.w.aim.x == -1.0, "and not at 0.19")
	feed(s, key_event(KEY_TAB, true))
	feed(s, motion_event(JOY_AXIS_RIGHT_Y, 1.0))
	s.tick(1.0 / 60.0)
	check(s.w.aim.x == -1.0, "in build mode the right stick does not aim")
	feed(s, key_event(KEY_TAB, true))
	feed(s, motion_event(JOY_AXIS_RIGHT_Y, 0.0))
	feed(s, key_event(KEY_TAB, true))
	feed(s, motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.24))
	s.tick(1.0 / 60.0)
	check(not s.last_events.has("place:fire"), "RT at 0.24 is not pressed")
	feed(s, motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.3))
	s.tick(1.0 / 60.0)
	check(s.last_events.has("place:fire"), "in build mode RT above 0.25 places")
	feed(s, motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	s.joy_connection(false)
	check(s.pad_state() == null, "a lost pad is forgotten")
	s.queue_free()
	return true


func test_scene_view_and_menu_buttons() -> bool:
	# game.js:569-570: View opens the bag, Menu pauses (standard pad buttons 8 and 9).
	var s := _scene()
	feed(s, key_event(KEY_F2, true))
	feed(s, button_event(JOY_BUTTON_BACK, true))
	s.tick(1.0 / 60.0)
	check(s.w.paused and s.w.menu_kind == "bag", "View opens the bag")
	feed(s, button_event(JOY_BUTTON_BACK, false))
	for e in tap(KEY_ESCAPE):
		feed(s, e)
	feed(s, button_event(JOY_BUTTON_START, true))
	s.tick(1.0 / 60.0)
	check(s.w.paused and s.w.menu_kind == "pause", "Menu pauses")
	s.queue_free()
	return true

func test_scene_presets_and_checkpoint() -> bool:
	var s := _scene()
	for i in 4:
		feed(s, key_event(KEY_F1 + i, true))
		check(s.preset == i and s.log_lines.size() >= 1, "F%d loads preset %s" % [i + 1, DemoText.PRESETS[i][0]])
	check(s.w.state.boatId != null and s.w.state.alienFollowing, "F4: Simm in a boat with a following Nups")
	feed(s, key_event(KEY_F11, true))
	s.tick(1.0 / 60.0)
	check(s.preset == 4 and s.w.target != null and s.w.target.kind == "npc" and s.w.resources.size() == 1, "F11: beside Bronkings and a tree, Bronkings is the target")
	feed(s, key_event(KEY_F12, true))
	check(s.preset == 5 and Rules.used_slots(s.w.state) == 20 and s.w.state.alienFriend and not s.w.state.alienFollowing, "F12: a full bag and Nups waiting by the nest")
	feed(s, key_event(KEY_DELETE, true))
	check(s.w.state.inventory.wood == 380 and Rules.used_slots(s.w.state) == 19, "Delete takes one stack of 20 out of the bag")
	feed(s, key_event(KEY_F4, true))
	feed(s, key_event(KEY_D, true))
	run_frames(s, 60)
	feed(s, key_event(KEY_D, false))
	check(near(s.w.state.player.x - 2600, 85.0, 1e-6), "a boat moves at 85 px/s")
	check(s.w.state.alien.x == 2502.0, "Nups stays on the shore")
	feed(s, key_event(KEY_F3, true))
	run_frames(s, 14 * 60)
	check(s.w.state.inventory.berries == Rules.HELPER_BERRIES and s.toast == Rules.MSG_NEST, "F3: 4 berries after 14 s (star rank 3, Usin abiline)")
	feed(s, key_event(KEY_F5, true))
	check(s.w.stored != null, "F5 saves to memory")
	var work: float = s.w.state.alienWork
	run_frames(s, 60)
	feed(s, key_event(KEY_F9, true))
	check(s.w.state.alienWork == work and s.w.started, "F9 loads the save")
	feed(s, key_event(KEY_F2, true))
	feed(s, key_event(KEY_F6, true))
	check(s.w.state.inCave and s.w.state.alien.inCave and s.w.state.alien.x == s.w.state.player.x + 35, "F6 enters the forest cave and Nups comes along")
	feed(s, key_event(KEY_F8, true))
	check(s.w.state.inCave and s.w.state.get("interior", null) == null, "F8 does nothing in a cave")
	feed(s, key_event(KEY_F6, true))
	check(not s.w.state.inCave and not s.w.state.alien.inCave, "F6 again leaves it")
	feed(s, key_event(KEY_F7, true))
	check(s.w.state.caveKind == "volcano", "F7 enters the volcano cave")
	feed(s, key_event(KEY_F7, true))
	feed(s, key_event(KEY_F8, true))
	check(s.w.state.interior != null and not Rules.visible(s.w), "F8 enters the house; Nups is not drawn there")
	feed(s, key_event(KEY_F8, true))
	check(s.w.state.interior == null, "F8 again leaves")
	feed(s, key_event(KEY_TAB, true))
	check(s.w.build_type == "fire", "Tab turns build mode on")
	for e in tap(KEY_ESCAPE):
		feed(s, e)
	check(s.w.build_type == null and not s.w.paused, "Esc leaves build mode first")
	feed(s, key_event(KEY_D, true))
	feed(s, key_event(KEY_F10, true))
	s.tick(1.0 / 60.0)
	check(s.w.death != null, "F10 empties the hearts and the defeat starts")
	run_frames(s, 200)
	check(s.w.death == null and s.toast == Rules.MSG_MORNING, "the morning comes")
	var x0: float = s.w.state.player.x
	run_frames(s, 30)
	check(s.w.state.player.x == x0, "the defeat dropped the held key")
	s.w.stored = null
	feed(s, key_event(KEY_D, true))
	s.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	x0 = s.w.state.player.x
	run_frames(s, 30)
	check(s.w.stored != null and s.w.state.player.x == x0, "losing focus saves and drops held keys")
	s.queue_free()
	return true


func test_demo_text_covers_every_toast() -> bool:
	for m in [Rules.MSG_METEOR, Rules.MSG_FRIEND, Rules.MSG_FIND_FIRST, Rules.MSG_WAIT, Rules.MSG_COME, Rules.MSG_TOO_FAR,
			Rules.MSG_NEST, Rules.MSG_CAVE, Rules.MSG_HOUSE, Rules.MSG_MORNING, Rules.MSG_WELCOME_BACK, Rules.MSG_FIRST_START,
			Rules.MSG_PICKED_UP, Rules.MSG_BAG_FULL_SHORT, Rules.MSG_CRYSTAL, Rules.MSG_NEED_TOOLS]:
		check(DemoText.TOAST_EN.has(m), "English for %s" % m.left(30))
	var demo = load("res://demo/nups_demo.gd")
	check(demo.toast_english(Rules.MSG_BAG_FULL % golden.names.berries) == DemoText.BAG_FULL_EN % golden.names.berries, "English for the bag-full toast")
	var dash := String.chr(0x2014)
	for t in DemoText.TOAST_EN.values() + DemoText.HELP + [DemoText.BAG_FULL_EN]:
		check(not t.contains(dash) and not t.contains(String.chr(0x2013)), "no long dash in the demo's own text")
	for p in DemoText.PRESETS:
		check(not p[1].contains(dash), "no long dash in preset %s" % p[0])
	return true
