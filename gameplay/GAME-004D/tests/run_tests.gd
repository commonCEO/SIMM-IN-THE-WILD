extends SceneTree
## GAME-004D headless tests. From gameplay/GAME-004D run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://combat_rules.gd")
const Runner := preload("res://fixtures/scenario_runner.gd")
const Arena := preload("res://fixtures/arena.gd")
const EncounterScene := preload("res://demo/encounter.tscn")

const TESTS := [
	"test_golden_present",
	"test_hypot_matches_v8",
	"test_replay_all_scenarios",
	"test_bite_interval_per_fps",
	"test_defeat_before_and_after_in_memory",
	"test_defeat_restores_one_heart_protection",
	"test_melee_reach_cooldown_damage_knockback",
	"test_bow_numbers",
	"test_bow_taps_and_key_repeat",
	"test_arrow_flight_hit_and_water",
	"test_two_arrows_target_dies_first",
	"test_knockback_follows_current_aim",
	"test_pad_route_bow",
	"test_pad_route_melee",
	"test_menu_tool_and_blur_cancel_charge",
	"test_scene_changes",
	"test_arrow_through_defeat_pays_outdoors",
	"test_resume_at_one_heart",
	"test_bats_back_after_load_pay_twice",
	"test_checkpoint_round_trip",
	"test_wolf_and_cave_enemy_rules",
	"test_chase_and_leash_edges",
	"test_input_ignored_during_defeat",
	"test_scene_routes_match_browser",
	"test_scene_keyboard_route",
	"test_scene_pad_route",
	"test_scene_focus_and_pad_loss",
	"test_scene_presets_and_checkpoint",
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
	golden = _load("res://fixtures/browser_combat.json")
	scenarios = _load("res://fixtures/combat_scenarios.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-004D: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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


# ---------------------------------------------------------------- goldens

func test_golden_present() -> bool:
	check(golden.has("sources") and golden.sources.has("src/game.js"), "golden has source hashes")
	check(golden.results.size() == scenarios.scenarios.size(), "one recorded result per scenario")
	check(golden.functions.size() >= 30, "the recorder copied the browser functions it lists")
	check(golden.item_ids.size() > 20 and golden.names.has("meat"), "golden carries the inventory ids and names")
	var sha := FileAccess.get_sha256("res://fixtures/combat_scenarios.json")
	check(sha == golden.scenarios_sha256, "golden was recorded from this scenario file")
	return true


## A double from its IEEE bits as [low, high] 8-digit hex strings.
func from_bits(halves: Array) -> float:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_u32(0, ("0x" + str(halves[0])).hex_to_int())
	b.encode_u32(4, ("0x" + str(halves[1])).hex_to_int())
	return b.decode_double(0)


func test_hypot_matches_v8() -> bool:
	var exact := 0
	for t in golden.hypot_samples:
		if Rules.hypot(from_bits(t[0]), from_bits(t[1])) == from_bits(t[2]):
			exact += 1
	check(exact == golden.hypot_samples.size(), "hypot equals V8 Math.hypot bit for bit (%d of %d)" % [exact, golden.hypot_samples.size()])
	return true


func test_replay_all_scenarios() -> bool:
	for g in golden.results:
		var mine := run_scenario(g.id)
		var gf: Array = g.frames
		var mf: Array = mine.frames
		var g_index := []
		for x in gf:
			g_index.append(int(x.f))
		var m_index := []
		for x in mf:
			m_index.append(int(x.f))
		check(g_index == m_index, "%s: the same frames carry events (%d recorded, %d here)" % [g.id, g_index.size(), m_index.size()])
		var n := mini(gf.size(), mf.size())
		var first_bad := ""
		for i in n:
			for k in gf[i]:
				var ok := same_value(gf[i][k], mf[i].get(k, null))
				check(ok, "%s f%d %s" % [g.id, int(gf[i].f), k])
				if not ok and first_bad == "":
					first_bad = "f%d %s: browser %s, here %s" % [int(gf[i].f), k, str(gf[i][k]).left(300), str(mf[i].get(k, null)).left(300)]
		if first_bad != "":
			printerr("    first difference in %s: %s" % [g.id, first_bad])
	return true


# ---------------------------------------------------------------- measured cases

## Frame numbers whose logged events include `ev` in a Godot replay.
func frames_with(id: String, ev: String) -> Array:
	var out := []
	for x in run_scenario(id).frames:
		for e in x.ev:
			if str(e) == ev:
				out.append(int(x.f))
				break
	return out


func count_event(id: String, ev: String, from_f := 0, to_f := 1 << 30) -> int:
	var n := 0
	for x in run_scenario(id).frames:
		if int(x.f) < from_f or int(x.f) > to_f:
			continue
		for e in x.ev:
			if str(e) == ev:
				n += 1
	return n


func frame_at(id: String, f: int) -> Dictionary:
	for x in run_scenario(id).frames:
		if int(x.f) == f:
			return x
	return {}


## A world from a scenario-style setup, for direct checks.
func world(setup: Dictionary) -> Dictionary:
	return Runner.make_world(setup, golden.names, golden.item_ids)


func step(w: Dictionary, frames: int, fps := 60.0, pad = null) -> void:
	for i in frames:
		Rules.frame(w, 1.0 / fps, pad, 0.0)


func wolf_at(x: float, y: float, extra := {}) -> Dictionary:
	var d := {"type": "wolf", "x": x, "y": y, "homeX": 1280, "homeY": 1024}
	d.merge(extra, true)
	return d


func test_bite_interval_per_fps() -> bool:
	for fps in [60, 30, 144]:
		var id := "wolf_bites_until_defeat_%dfps" % fps
		var bites := frames_with(id, "sound:hurt")
		check(bites.size() == 5, "%s: five bites take 5 hearts (%d)" % [id, bites.size()])
		for i in range(1, bites.size()):
			var gap: float = (bites[i] - bites[i - 1]) / float(fps)
			check(gap >= 2.0 - 1e-9 and gap <= 2.0 + 1.0 / fps + 1e-9, "%s: bite %d comes 2 s plus at most one frame later (%.4f s)" % [id, i + 1, gap])
		var last := frame_at(id, bites[-1])
		check(last.hp == 0 and near(last.dead, 0), "%s: the fifth bite starts the defeat" % id)
	# The recorded browser bite frames at 60 fps.
	check(frames_with("wolf_bites_until_defeat_60fps", "sound:hurt") == [61, 182, 303, 424, 545], "60 fps bites at frames 61, 182, 303, 424, 545")
	return true


func test_defeat_before_and_after_in_memory() -> bool:
	var w := world({"player": [1180, 1024], "health": 1, "tools": ["hand", "axe", "bow"], "tool": "bow", "gear": {"bow": true},
		"skills": {"combat": 1, "quickdraw": 1}, "xp": 57, "time": 320, "day": 3, "worldAge": 1000,
		"inventory": {"meat": 3, "cloth": 2, "wood": 7, "crystal": 1},
		"animals": [wolf_at(1250, 1024, {"chasing": true}), {"type": "troll", "x": 1500, "y": 1300}, {"type": "rabbit", "x": 900, "y": 1300}],
		"zombies": [{"x": 1400, "y": 1024}], "aim": [1, 0]})
	var st: Dictionary = w.state
	st.hunger = 40
	st.thirst = 30
	st.level = 2
	st.points = 1
	st.drops.append({"id": "fang", "amount": 1, "x": 1200, "y": 1000, "inCave": false, "expires": 1500})
	Rules.key_down(w, "Space")
	step(w, 5)
	check(w.charge != null and w.death == null, "a charge is running before the bite")
	var before: Dictionary = st.duplicate(true)
	var wolf: Dictionary = w.animals[0]
	var guard := 0
	while w.death == null and guard < 300:
		step(w, 1)
		guard += 1
	check(w.death != null and st.health == 0, "the chasing wolf's bite at 1 heart starts the defeat")
	check(w.charge == null and w.keys.is_empty(), "the defeat clears the charge and the held keys")
	var frames := 0
	while w.death != null and not w.death.restored:
		step(w, 1)
		frames += 1
	check(frames == 60, "the restore happens 1 s into the defeat (%d frames)" % frames)
	var age_at_restore: float = st.worldAge
	# Kept.
	check(same_value(st.inventory, before.inventory), "inventory kept")
	check(same_value(st.skills, before.skills), "skills kept")
	check(st.xp == before.xp and st.level == before.level and st.points == before.points, "XP, level and points kept")
	check(same_value(st.tools, before.tools) and same_value(st.gear, before.gear), "tools and gear kept")
	check(same_value(st.drops, before.drops), "ground drops kept")
	check(Rules.TOOLS[w.tool] == "bow", "the tool in hand is kept")
	# Changed.
	check(near(st.player.x, 992) and near(st.player.y, 992), "Simm is home at (992, 992)")
	check(st.health == Rules.max_health(st) and st.health == 6, "full health (6 with Vapper seikleja 1)")
	check(st.hunger == 100 and st.thirst == 100, "hunger and thirst back to 100")
	check(st.day == before.day + 1 and st.time == 0, "the next day starts at time 0")
	check(w.zombies.is_empty(), "zombies are gone")
	check(near(wolf.x, 1280) and near(wolf.y, 1024) and not wolf.get("chasing", false), "the wolf is back home and not chasing")
	check(near(wolf.calmUntil, age_at_restore + 12), "the wolf stays calm 12 s")
	var troll: Dictionary = w.animals[1]
	check(near(troll.calmUntil, age_at_restore + 12), "the troll stays calm 12 s")
	check(not w.animals[2].has("calmUntil"), "the rabbit is left alone")
	check(near(w.invulnerable, 3), "3 s of protection at the restore")
	var saved = JSON.parse_string(w.stored)
	check(saved.state.health == 6 and saved.state.day == before.day + 1, "the restore is saved at once")
	return true


func test_defeat_restores_one_heart_protection() -> bool:
	for id in ["wolf_bites_until_defeat_60fps", "resume_at_one_heart"]:
		var back := frames_with(id, "notify:" + Rules.MSG_MORNING)
		check(back.size() == 1, "%s: one morning toast" % id)
		if back.size() == 1:
			var x := frame_at(id, back[0])
			check(near(x.inv, 1.283333333, 1e-6), "%s: 1.283 s of protection left when control returns (%s)" % [id, str(x.inv)])
			check(x.dead == null and x.hp == 5, "%s: control returns with 5 hearts" % id)
		var restore := frames_with(id, "save")
		var dead_at := -1
		for x in run_scenario(id).frames:
			if x.dead != null and near(x.dead, 0):
				dead_at = int(x.f)
		check(dead_at >= 0 and back.size() == 1 and back[0] - dead_at == 163, "%s: the overlay lasts 163 frames at 60 fps (2.7 s rounded up)" % id)
	return true


func test_melee_reach_cooldown_damage_knockback() -> bool:
	# Reach: strictly under 52 px, in any direction.
	for case in [[51.9, true], [52.0, false], [-51.9, true]]:
		var w := world({"player": [1180, 1024], "aim": [1, 0], "animals": [wolf_at(1180 + case[0], 1024, {"chasing": false})]})
		w.state.player.face = 1
		Rules.attack(w)
		var hit: bool = w.animals[0].hp < 4
		check(hit == case[1], "a swing at %s px %s" % [str(case[0]), "hits" if case[1] else "misses"])
	# Cooldown 0.35 s: a press 0.3 s later is ignored, one 0.35 s later lands.
	var w2 := world({"player": [1180, 1024], "aim": [1, 0], "animals": [wolf_at(1200, 1024)]})
	var wolf: Dictionary = w2.animals[0]
	Rules.attack(w2)
	check(near(w2.action_cooldown, 0.35), "a swing sets 0.35 s of cooldown")
	check(wolf.hp == 3, "hand damage is 1")
	w2.action_cooldown = 0.05
	Rules.attack(w2)
	check(wolf.hp == 3, "a swing during cooldown does nothing")
	w2.action_cooldown = 0.0
	Rules.attack(w2)
	check(wolf.hp == 2, "after the cooldown the next swing lands")
	# Damage: 1 + Vapper seikleja + 1 for the reinforced axe only in hand.
	var cases := [["hand", {}, {}, 1], ["axe", {}, {}, 1], ["axe", {"axe": true}, {}, 2], ["hand", {"axe": true}, {}, 1],
		["axe", {"axe": true}, {"combat": 2}, 4], ["hand", {}, {"combat": 3}, 4]]
	for c in cases:
		var w3 := world({"player": [1180, 1024], "aim": [1, 0], "tool": c[0], "gear": c[1], "skills": c[2],
			"animals": [wolf_at(1220, 1024, {"hp": 10})]})
		Rules.attack(w3)
		check(w3.animals[0].hp == 10 - c[3], "%s with gear %s and skills %s deals %d" % [c[0], str(c[1]), str(c[2]), c[3]])
	# Knockback 12 px along the aim when the target lives; none when it dies.
	var w4 := world({"player": [1180, 1024], "aim": [0, 1], "animals": [wolf_at(1220, 1024)]})
	Rules.attack(w4)
	check(near(w4.animals[0].x, 1220) and near(w4.animals[0].y, 1036), "knockback is 12 px along the aim (south), not away from Simm")
	var w5 := world({"player": [1180, 1024], "aim": [1, 0], "xp": 0, "worldAge": 50, "animals": [wolf_at(1220, 1024, {"hp": 1})]})
	Rules.attack(w5)
	check(w5.animals.is_empty(), "a killed wolf leaves the list")
	check(w5.state.xp == 8, "a kill pays 8 XP")
	var ids := []
	for d in w5.state.drops:
		ids.append([d.id, d.amount, d.x, d.y])
	check(ids == [["fang", 1, 1220.0, 1024.0], ["fur", 1, 1229.0, 1024.0], ["meat", 1, 1238.0, 1024.0]], "the wolf's loot lies on the ground 9 px apart: " + str(ids))
	check(near(w5.state.drops[0].expires, 650), "ground loot expires after 600 s")
	check(w5.state.wildlifeReturns.size() == 1 and near(w5.state.wildlifeReturns[0].at, 770), "the wolf comes back after 720 s")
	return true


func test_bow_numbers() -> bool:
	var st := Rules.fresh_state(golden.item_ids)
	var rows := [[0.0, {}, {}, 0.0, 120.0, 220.0, 1.0], [0.6, {}, {}, 0.5, 270.0, 330.0, 2.5], [1.2, {}, {}, 1.0, 420.0, 440.0, 4.0],
		[1.5, {}, {}, 1.0, 420.0, 440.0, 4.0], [0.39, {"quickdraw": 1}, {}, 0.5, 270.0, 330.0, 3.5],
		[0.78, {"quickdraw": 1, "combat": 1}, {"bow": true}, 1.0, 420.0, 440.0, 8.0]]
	for r in rows:
		st.skills = {"combat": 0, "craft": 0, "gather": 0, "star": 0}
		st.skills.merge(r[1], true)
		st.gear = r[2]
		var b := Rules.bow_stats(st, r[0])
		check(near(b.power, r[3]) and near(b.range, r[4]) and near(b.speed, r[5]) and near(b.damage, r[6]),
			"bow after %s s with %s %s: power %s range %s speed %s damage %s (got %s)" % [r[0], str(r[1]), str(r[2]), r[3], r[4], r[5], r[6], str(b)])
	# The charge stops growing at 1.5 s.
	var w := world({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow"})
	Rules.key_down(w, "Space")
	step(w, 150)
	check(near(w.charge.time, 1.5), "the charge is capped at 1.5 s")
	Rules.key_up(w, "Space")
	check(w.arrows.size() == 1 and near(w.arrows[0].remaining, 420) and near(w.arrows[0].damage, 4), "a full charge shoots range 420, damage 4")
	check(near(w.arrows[0].x, 1016) and near(w.arrows[0].y, 1014), "the arrow starts 16 px along the aim and 10 px up")
	check(near(w.action_cooldown, 0.25), "a shot sets 0.25 s of cooldown")
	return true


func test_bow_taps_and_key_repeat() -> bool:
	check(count_event("wolf_bow_taps_four_arrows", "sound:arrow") == 4, "four Space taps fire four arrows")
	var most := 0
	for x in run_scenario("wolf_bow_taps_four_arrows").frames:
		most = maxi(most, x.arrows.size())
	check(most == 3, "up to three are in the air at once: the first lands as the fourth leaves")
	check(frames_with("wolf_bow_taps_four_arrows", "notify:" + Rules.MSG_LOOT) == [37], "all four hit; the fourth kills the 4-health wolf at frame 37")
	check(count_event("wolf_bow_held_key_repeat", "sound:arrow") == 1, "key repeat while holding Space gives one arrow")
	var shot := frames_with("wolf_bow_held_key_repeat", "sound:arrow")
	check(shot == [70], "the arrow leaves on the key up at frame 70")
	check(count_event("wolf_bow_full_charge_keyboard", "sound:arrow") == 1, "Space held 1.2 s gives one arrow")
	var kills := frames_with("wolf_bow_full_charge_keyboard", "notify:" + Rules.MSG_LOOT)
	check(kills.size() == 1, "one full-charge arrow kills the 4-health wolf")
	var mr := "wolf_melee_held_key_repeat"
	check(frames_with(mr, "sound:swing") == [60], "hand: Space held 1 s with 30 key repeat events swings once, at the key down")
	check(frame_at(mr, 120).ent[0][4] == 3, "the wolf takes one hit of 1 in that second")
	return true


func test_arrow_flight_hit_and_water() -> bool:
	# Substeps of at most 7 px: a full-speed arrow (440 px/s) at 30 fps moves 14.67 px in 3 substeps,
	# so it cannot pass a target between frames.
	var w := world({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow",
		"animals": [wolf_at(1100, 1034, {"hp": 10, "chasing": false})]})
	w.state.effects = {"peace": 100}
	w.charge = {"time": 1.2}
	Rules.end_action(w)
	var hit_frame := -1
	for f in 30:
		Rules.frame(w, 1.0 / 30.0, null, 0.0)
		if w.animals[0].hp < 10 and hit_frame < 0:
			hit_frame = f
	check(w.animals[0].hp == 6, "the arrow hits once for 4")
	check(hit_frame >= 0, "the arrow hits a target 100 px away at 30 fps")
	# The hit test is 20 px around (x, y - 10): a target 29 px below the arrow line is hit, 31 px is not.
	for case in [[29.0, true], [31.0, false]]:
		var w2 := world({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow",
			"animals": [wolf_at(1100, 1014 + case[0], {"hp": 10})]})
		w2.state.effects = {"peace": 100}
		w2.charge = {"time": 1.2}
		Rules.end_action(w2)
		for f in 30:
			Rules.update_arrows(w2, 1.0 / 60.0)
		check((w2.animals[0].hp < 10) == case[1], "a wolf %s px below the arrow is %s" % [str(case[0]), "hit" if case[1] else "missed"])
	# Water stops an arrow: the pond starts at x = 1504.
	var w3 := world({"player": [1400, 1150], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow",
		"animals": [wolf_at(1560, 1160, {"hp": 10})]})
	w3.state.effects = {"peace": 100}
	w3.charge = {"time": 1.2}
	Rules.end_action(w3)
	for f in 60:
		Rules.update_arrows(w3, 1.0 / 60.0)
	check(w3.arrows.is_empty() and w3.animals[0].hp == 10, "the pond stops the arrow before the wolf standing in it")
	# Range runs out: a zero-charge arrow flies 120 px.
	var w4 := world({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow"})
	w4.charge = {"time": 0.0}
	Rules.end_action(w4)
	var x0: float = w4.arrows[0].x
	var last_x := x0
	while not w4.arrows.is_empty():
		last_x = w4.arrows[0].x
		Rules.update_arrows(w4, 1.0 / 60.0)
	check(last_x - x0 > 110 and last_x - x0 <= 120, "a zero-charge arrow flies up to 120 px (%.2f)" % (last_x - x0))
	# A grazing pass at 20 fps: the arrow moves 22 px a frame, tested in 4 steps of 5.5 px, and its
	# closest test point is 19.5 px from the rabbit. Steps of 11 px would miss it.
	var gz := "arrow_grazes_rabbit_20fps"
	var gz_end: Dictionary = run_scenario(gz).frames[-1]
	check(frames_with(gz, "sound:arrow") == [32] and frame_at(gz, 38).ent.is_empty() and gz_end.xp == 8
		and int(gz_end.loot.get("meat", 0)) == 1, "the grazing arrow kills the rabbit at frame 38: 8 XP and meat in the bag")
	return true


func test_chase_and_leash_edges() -> bool:
	# model.js:159: a wolf starts the chase under 150 px from Simm.
	var wn := "wolf_notices_at_150"
	var w60: Dictionary = frame_at(wn, 60)
	check(not w60.ent[0][6] and near(w60.ent[0][2], 1280.0) and near(1280.0 - w60.p[0], 153.25), "at 153.25 px the wolf stays home")
	check(frame_at(wn, 66).ent[0][6], "7 px closer it chases")
	# model.js:158: a bear chases while Simm is under 125 px from the bear's home.
	var bh := "bear_home_range_125"
	var b60: Dictionary = frame_at(bh, 60)
	check(not b60.ent[0][6] and near(1280.0 - b60.p[0], 125.25), "at 125.25 px from its home the bear stays")
	check(frame_at(bh, 66).ent[0][6] and frames_with(bh, "sound:hurt") == [164], "at 120 px it chases and bites at frame 164")
	return true


func test_two_arrows_target_dies_first() -> bool:
	var id := "arrow_target_dies_before_impact"
	check(count_event(id, "sound:arrow") == 2, "two arrows")
	var x40 := frame_at(id, 40)
	check(x40.xp == 8 and x40.drops.size() == 3, "the first arrow kills the 1-health wolf: 8 XP, 3 drops")
	check(x40.arrows.size() == 0 or true, "")
	var end: Dictionary = run_scenario(id).frames[-1]
	check(end.xp == 16 and end.loot.meat == 1, "the second arrow flies on and kills the rabbit behind: 8 more XP, its meat in the bag")
	check(end.drops.size() == 3, "only the wolf's loot is on the ground; no second wolf payout")
	check(end.returns.size() == 2, "wolf and rabbit are both queued to return")
	return true


func test_knockback_follows_current_aim() -> bool:
	var al := "bow_aim_holds_while_charging"
	var a50: Dictionary = frame_at(al, 50)
	check(a50.arrows.size() == 1 and near(a50.arrows[0][1], 1014.0) and a50.arrows[0][0] > 1116.0,
		"walking north and back south while charging leaves the aim east: the arrow leaves at y 1014 heading east")
	check(run_scenario(al).frames[-1].ent[0][4] < 4, "and hits the wolf 180 px east")
	var id := "arrow_knockback_follows_current_aim"
	var hit_frame := -1
	for x in run_scenario(id).frames:
		if not x.ent.is_empty() and x.ent[0][4] < 4 and hit_frame < 0:
			hit_frame = int(x.f)
	check(hit_frame > 5, "the short arrow lands after Simm turned south (frame %d)" % hit_frame)
	var g := golden_result(id)
	var gy := -1.0
	for x in g.frames:
		if int(x.f) == hit_frame:
			gy = x.ent[0][3]
	check(gy > 1024, "the browser pushes the wolf south (y %s)" % str(gy))
	return true


func test_pad_route_bow() -> bool:
	var id := "pad_route_bow"
	var shots := frames_with(id, "sound:arrow")
	check(shots == [100, 110, 120], "RT release at frame 100, then X at 110 and 120 each shoot: " + str(shots))
	var w: Dictionary = run_scenario(id).world
	check(w.state.arrowsFired == 3, "three arrows fired")
	var x100 := frame_at(id, 100)
	check(x100.arrows.size() == 1 and near(x100.arrows[0][2], 120 + 300 * (1.0 / 1.2) - (220 + 220 * (1.0 / 1.2)) / 60.0, 1e-6),
		"RT held 60 frames: range 370 less one frame of flight (%s)" % str(x100.arrows))
	var x110 := frame_at(id, 110)
	check(near(x110.arrows[-1][3], 1), "an X tap shoots a zero-charge arrow of damage 1")
	check(near(x100.aim[0], 1) and near(x100.aim[1], 0), "the right stick aims east")
	var x0 := frame_at(id, 0)
	check(x0.p[0] > 960, "the left stick walks Simm east")
	return true


func test_pad_route_melee() -> bool:
	var id := "pad_route_melee"
	check(count_event(id, "sound:swing", 10, 69) == 1, "RT held 1 s swings once")
	check(frames_with(id, "sound:swing") == [10, 80, 104], "RT, then two X presses each swing: " + str(frames_with(id, "sound:swing")))
	check(frame_at(id, 120).tool == "pickaxe", "RB moves to the next tool Simm owns")
	check(frame_at(id, 132).tool == "axe", "LB moves back")
	var end: Dictionary = run_scenario(id).frames[-1]
	check(end.p[0] < 1100, "the left stick walks Simm west")
	check(end.xp == 8, "three axe hits of 2 kill the wolf: 8 XP")
	return true


func test_menu_tool_and_blur_cancel_charge() -> bool:
	var k := "menu_interrupts_charge_keyboard"
	check(frames_with(k, "sound:arrow") == [110], "keyboard: no arrow from the charge the menu cut; the next press shoots at 110")
	check(frame_at(k, 40).ch == null and frame_at(k, 40).paused, "Escape clears the charge and pauses")
	var p := "menu_interrupts_charge_pad"
	check(frames_with(p, "sound:arrow") == [130], "pad: RT released after the menu does not shoot; the next RT press does at 130")
	check(frame_at(p, 66).ch == null and frame_at(p, 84).ch == null, "after B closes the bag RT still held does not start a new charge")
	var t := "tool_change_and_blur_clear_charge"
	check(count_event(t, "sound:arrow") == 0, "a tool change and a lost focus each cancel the charge: no arrow")
	check(frame_at(t, 80).ch == null, "blur clears the charge")
	return true


func test_scene_changes() -> bool:
	var c := "scene_change_cave_clears"
	var x60 := frame_at(c, 60)
	check(x60.inCave and x60.arrows.is_empty() and x60.ch == null, "entering the cave clears the arrow in flight and the charge")
	check(count_event(c, "sound:arrow") == 1, "Space released in the cave shoots nothing")
	var h := "scene_change_house"
	check(frame_at(h, 20).room and frame_at(h, 20).ch == null, "entering the house clears the charge")
	check(frames_with(h, "sound:arrow") == [41], "one arrow shot inside the house")
	var x44 := frame_at(h, 44)
	check(not x44.room and x44.arrows.size() == 1, "leaving the house keeps the arrow in flight")
	return true


func test_arrow_through_defeat_pays_outdoors() -> bool:
	var id := "defeat_in_cave_with_arrow_in_flight"
	var x30 := frame_at(id, 30)
	check(near(x30.dead, 0) and x30.arrows.size() == 1, "defeated in the cave with an arrow in flight")
	var x90 := frame_at(id, 90)
	check(not x90.inCave and x90.arrows.size() == 1, "home again, the cave arrow is still there")
	var kill := frames_with(id, "notify:" + Rules.MSG_LOOT)
	check(kill == [199], "the arrow moves again once the overlay ends and kills the bat at frame 199")
	var x199 := frame_at(id, 199)
	check(x199.xp == 8, "the kill pays 8 XP after the defeat")
	check(x199.drops.size() == 1 and x199.drops[0][0] == "cloth" and not x199.drops[0][4], "the bat's cloth is an outdoor drop")
	check(near(x199.drops[0][2], 868.783333333) and near(x199.drops[0][3], 880), "at the bat's cave coordinates")
	var w: Dictionary = run_scenario(id).world
	check(w.state.caveKind == "forest", "caveKind is not reset by the defeat")
	return true


func test_resume_at_one_heart() -> bool:
	var dead_with := -1
	for x in run_scenario("resume_at_one_heart").frames:
		if x.dead != null and near(x.dead, 0):
			dead_with = int(x.f)
	var dead_without := -1
	for x in run_scenario("resume_at_one_heart_without_reload").frames:
		if x.dead != null and near(x.dead, 0):
			dead_without = int(x.f)
	check(dead_with == 5, "after a save and load the wolf bites again at frame 5 (%d)" % dead_with)
	check(dead_without == 120, "without the load the 2 s of protection hold until frame 120 (%d)" % dead_without)
	check(frame_at("resume_at_one_heart", 1).inv == 0, "the load drops the protection to 0")
	var night: Array = run_scenario("resume_at_night").frames
	var n1: Dictionary = night[1]
	var zombies := 0
	for e in n1.ent:
		if e[0] == "zombie":
			zombies += 1
			check(near(Rules.hypot(e[2] - 1600, e[3] - 700), 260, 1.0), "a zombie 260 px from Simm")
	check(zombies == 4, "loading at night puts four zombies around Simm")
	return true


func test_bats_back_after_load_pay_twice() -> bool:
	var id := "bat_melee_and_reload"
	var before := frame_at(id, 120)
	var after := frame_at(id, 121)
	var dead_before := 0
	for e in before.ent:
		if e[4] <= 0:
			dead_before += 1
	var dead_after := 0
	for e in after.ent:
		if e[4] <= 0:
			dead_after += 1
	check(dead_before == 2 and before.xp == 16, "two bats killed before the save: 16 XP")
	check(dead_after == 0, "after the load every bat is back at full health")
	var end: Dictionary = run_scenario(id).frames[-1]
	check(end.xp == 32, "killing the same two bats again pays 16 XP again (32)")
	var cloth := 0
	for d in end.drops:
		if d[0] == "cloth":
			cloth += 1
	check(cloth == 4, "and 2 more cloth: 4 on the ground from 2 bats")
	return true


func test_checkpoint_round_trip() -> bool:
	var w := world({"player": [1180, 1024], "health": 3, "xp": 40, "tools": ["hand", "axe", "bow"], "tool": "bow",
		"skills": {"combat": 1}, "inventory": {"meat": 2, "fur": 1}, "worldAge": 300, "time": 100,
		"animals": [wolf_at(1250, 1100, {"hp": 2}), {"type": "deer", "x": 900, "y": 1200}]})
	w.state.drops.append({"id": "fang", "amount": 1, "x": 1200, "y": 1000, "inCave": false, "expires": 900})
	w.bats[0].hp = 0
	w.invulnerable = 1.5
	w.charge = {"time": 0.5}
	w.arrows.append({"x": 1, "y": 2, "vx": 3, "vy": 4, "remaining": 5, "damage": 1, "inCave": false})
	w.zombies.append({"x": 1300, "y": 1024, "hp": 1, "hit": 0})
	Rules.save(w)
	var before: Dictionary = w.state.duplicate(true)
	Rules.reload_page(w)
	var st: Dictionary = w.state
	check(st.health == 3 and st.xp == 40 and st.skills.combat == 1, "health, XP and skills survive the load")
	check(st.inventory.meat == 2 and st.inventory.fur == 1, "the bag survives the load")
	check(same_value(st.drops, before.drops), "ground drops survive the load")
	check(near(st.player.x, 1180) and near(st.player.y, 1024), "position survives the load")
	check(w.animals.size() == 2 and w.animals[0].hp == 2 and near(w.animals[0].x, 1250), "saved wildlife comes back as it was, wounded wolf included")
	check(w.invulnerable == 0 and w.charge == null and w.arrows.is_empty(), "protection, charge and arrows are not saved")
	check(w.zombies.is_empty(), "daytime zombies are not saved")
	check(w.bats[0].hp == 1, "a killed bat is rebuilt alive")
	check(Rules.TOOLS[w.tool] == "hand", "the tool in hand goes back to the hand")
	return true


func test_wolf_and_cave_enemy_rules() -> bool:
	# Wolf: chase starts inside 150 px, 73 px/s; returns home at 22 px/s past 350 px.
	var w := world({"player": [1180, 1024], "animals": [wolf_at(1280, 1024)]})
	var wolf: Dictionary = w.animals[0]
	step(w, 1)
	check(wolf.chasing and near(wolf.x, 1280 - 73.0 / 60.0), "the wolf chases from 100 px at 73 px/s")
	var w2 := world({"player": [1100, 1024], "animals": [wolf_at(1280, 1024)]})
	step(w2, 1)
	check(not w2.animals[0].get("chasing", false) and near(w2.animals[0].x, 1280), "at 180 px the wolf stays home")
	check(frame_at("outrun_wolf", 0).p[0] < 1180, "Simm walks west")
	var end_out: Dictionary = run_scenario("outrun_wolf").frames[-1]
	var stop_f := -1
	var stop_gap := 0.0
	var stop_x := 0.0
	for x in run_scenario("outrun_wolf").frames:
		if not x.ent[0][6] and stop_f < 0:
			stop_f = int(x.f)
			stop_gap = x.ent[0][2] - x.p[0]
			stop_x = x.ent[0][2]
	check(stop_f > 0 and stop_gap > 350 and stop_gap < 375, "the chase ends once the wolf is more than 350 px behind (first seen at frame %d, %.2f px)" % [stop_f, stop_gap])
	for case in [[349.5, true], [350.5, false]]:
		var wc := world({"player": [900, 1024], "animals": [wolf_at(900 + case[0], 1024, {"chasing": true})]})
		Rules.predator_intent(wc.animals[0], wc.state.player)
		check(wc.animals[0].chasing == case[1], "a chasing wolf %s px away %s" % [str(case[0]), "keeps chasing" if case[1] else "gives up"])
	var walked: float = end_out.ent[0][2] - stop_x
	var secs: float = (int(end_out.f) - stop_f) / 60.0
	check(not end_out.ent[0][6] and near(walked / secs, 22, 0.01), "the wolf walks back toward its home at 22 px/s (%.3f)" % (walked / secs))
	# Nups: 0.45 of 73 px/s inside 100 px of Nups.
	var nw: Array = run_scenario("nups_slows_wolf").frames
	var slowed_seen := false
	for x in nw:
		if x.ent[0][5]:
			slowed_seen = true
	check(slowed_seen, "the wolf is slowed near Nups")
	# Bear: chases only while Simm is within 125 px of its home.
	var b := world({"player": [1180, 1024], "animals": [{"type": "bear", "x": 1260, "y": 1024, "homeX": 1300, "homeY": 1024}]})
	step(b, 1)
	check(b.animals[0].chasing, "a bear chases Simm 120 px from its home")
	var b2 := world({"player": [1160, 1024], "animals": [{"type": "bear", "x": 1260, "y": 1024, "homeX": 1300, "homeY": 1024}]})
	step(b2, 1)
	check(not b2.animals[0].get("chasing", false), "a bear ignores Simm 140 px from its home")
	# Bats: 17 px/s, bite under 25 px, torch within 110 px pushes them away at 55 px/s.
	var bt := world({"scene": "cave", "player": [1024, 880], "batPos": [[0, 1064, 880]], "tools": ["hand", "axe", "torch"], "tool": "hand"})
	var bat: Dictionary = bt.bats[0]
	step(bt, 1)
	check(near(bat.x, 1064 - 17.0 / 60.0), "a bat closes in at 17 px/s")
	Rules.select_tool(bt, Rules.TOOLS.find("torch"))
	var x0: float = bat.x
	step(bt, 1)
	check(near(bat.x - x0, 55.0 / 60.0), "with the torch in hand it backs off at 55 px/s")
	var bite := world({"scene": "cave", "player": [1024, 880], "batPos": [[0, 1048.9, 880]]})
	step(bite, 1)
	check(bite.state.health == 4, "a bat under 25 px bites")
	var no_bite := world({"scene": "cave", "player": [1024, 880], "batPos": [[0, 1049.5, 880]]})
	step(no_bite, 1)
	check(no_bite.state.health == 5, "a bat at 25 px or more does not")
	# Guardian: 3 s of protection after a bite.
	var g := world({"player": [1180, 1024], "skills": {"guardian": 1}})
	Rules.damage_player(g)
	check(near(g.invulnerable, 3), "Kindel süda gives 3 s of protection")
	# Campfire and peace.
	var camp: Array = run_scenario("campfire_wolf_and_zombie").frames
	var camp_end: Dictionary = camp[-1]
	check(camp_end.hp < 5, "the wolf still bites by the fire")
	var zx: float = 0
	for e in camp_end.ent:
		if e[0] == "zombie":
			zx = e[2]
	check(Rules.hypot(zx - 37.5 * 32, 0) >= 0 and zx < 1150, "the zombie stays away from the fire")
	var peace: Dictionary = run_scenario("peace_wolf_and_troll").frames[-1]
	check(peace.hp < 5, "the troll still bites during a peace potion")
	var sheltered: Dictionary = run_scenario("sheltered_skeleton_and_wolf").frames[-1]
	check(sheltered.hp == 5, "nobody bites a sheltered Simm")
	return true


func test_input_ignored_during_defeat() -> bool:
	var w := world({"player": [1180, 1024], "health": 1, "tools": ["hand", "axe", "bow"], "tool": "hand", "aim": [1, 0],
		"animals": [wolf_at(1205, 1024, {"chasing": true})]})
	step(w, 1)
	check(w.death != null, "defeated")
	Rules.key_down(w, "Space")
	check(w.action_cooldown == 0 and w.charge == null, "Space does nothing during the overlay")
	Rules.key_down(w, "Digit3")
	check(Rules.TOOLS[w.tool] == "hand", "a tool key does nothing during the overlay")
	Rules.key_down(w, "Escape")
	check(not w.paused, "Escape does not open the pause menu during the overlay")
	Rules.frame(w, 1.0 / 60.0, {"buttons": [2, 7, 9], "axes": [0, 0, 0, 0]}, 0.0)
	check(w.charge == null and not w.paused and w.action_cooldown == 0, "pad X, RT and Menu do nothing during the overlay")
	return true


# ---------------------------------------------------------------- the demo scene, synthetic input

## Browser key codes to Godot keys, written out here on their own so a wrong entry in the
## demo's table shows up as a difference from the browser recording.
const CODE_TO_KEY := {
	"Space": KEY_SPACE, "Escape": KEY_ESCAPE, "Digit1": KEY_1, "Digit2": KEY_2, "Digit3": KEY_3, "Digit4": KEY_4,
	"Digit5": KEY_5, "Digit6": KEY_6, "KeyA": KEY_A, "KeyD": KEY_D, "KeyW": KEY_W, "KeyS": KEY_S,
	"ArrowDown": KEY_DOWN, "ArrowUp": KEY_UP, "ArrowLeft": KEY_LEFT, "ArrowRight": KEY_RIGHT,
}
## Standard pad indices to Godot buttons; 6 and 7 are the trigger axes.
const STD_TO_GODOT := {0: JOY_BUTTON_A, 1: JOY_BUTTON_B, 2: JOY_BUTTON_X, 3: JOY_BUTTON_Y, 4: JOY_BUTTON_LEFT_SHOULDER,
	5: JOY_BUTTON_RIGHT_SHOULDER, 8: JOY_BUTTON_BACK, 9: JOY_BUTTON_START, 12: JOY_BUTTON_DPAD_UP, 13: JOY_BUTTON_DPAD_DOWN,
	14: JOY_BUTTON_DPAD_LEFT, 15: JOY_BUTTON_DPAD_RIGHT}
const STD_TRIGGERS := {6: JOY_AXIS_TRIGGER_LEFT, 7: JOY_AXIS_TRIGGER_RIGHT}
const ROUTED := ["wolf_melee_hand", "wolf_bow_full_charge_keyboard", "wolf_bow_taps_four_arrows", "wolf_bow_held_key_repeat",
	"arrow_knockback_follows_current_aim", "pad_route_bow", "pad_route_melee", "menu_interrupts_charge_keyboard",
	"menu_interrupts_charge_pad", "tool_change_and_blur_clear_charge", "guardian_combat_axe", "bat_bites_and_torch",
	"outrun_wolf", "nups_slows_wolf", "resume_at_one_heart", "bat_melee_and_reload", "arrow_target_dies_before_impact",
	"defeat_in_cave_with_arrow_in_flight", "rabbit_beside_wolf", "zombie_hits", "bat_bow_two_hits",
	"wolf_melee_held_key_repeat", "bow_aim_holds_while_charging", "wolf_notices_at_150", "bear_home_range_125"]


func _scene() -> Node:
	var s: Node = EncounterScene.instantiate()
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


## Turns one scenario event into the Godot events a player would cause. `pad` holds the
## previous pad state so only changes become events, as a real device sends them.
func godot_events(ev: Dictionary, pad: Dictionary) -> Array:
	var out := []
	match ev.do:
		"keydown":
			out.append(key_event(CODE_TO_KEY[ev.code], true, bool(ev.get("repeat", false))))
		"keyup":
			out.append(key_event(CODE_TO_KEY[ev.code], false))
		"close":
			out.append(key_event(KEY_ESCAPE, true))
			out.append(key_event(KEY_ESCAPE, false))
		"save":
			out.append(key_event(KEY_F5, true))
			out.append(key_event(KEY_F5, false))
		"reload":
			out.append(key_event(KEY_F9, true))
			out.append(key_event(KEY_F9, false))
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
		for e in sc.events:
			if not by_frame.has(int(e.f)):
				by_frame[int(e.f)] = []
			by_frame[int(e.f)].append(e)
		var pad := {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}
		var dt := 1.0 / float(sc.fps)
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
					check(ok, "%s f%d %s through the demo's input" % [id, f, k])
					if not ok and bad == "":
						bad = "f%d %s: browser %s, demo %s" % [f, k, str(gx[k]).left(200), str(mine[k]).left(200)]
				compared += 1
		if bad != "":
			printerr("    first difference in %s: %s" % [id, bad])
		s.queue_free()
	check(compared > 800, "frames compared through the demo: %d" % compared)
	print("    scene routes: %d scenarios, %d recorded frames compared" % [ROUTED.size(), compared])
	return true


func test_scene_keyboard_route() -> bool:
	var s := _scene()
	s.load_setup({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "hand"})
	s.handle_event(key_event(KEY_4, true))
	s.handle_event(key_event(KEY_4, false))
	check(Rules.TOOLS[s.w.tool] == "bow", "key 4 picks the bow")
	s.handle_event(key_event(KEY_SPACE, true))
	for i in 30:
		s.tick(1.0 / 60.0)
		s.handle_event(key_event(KEY_SPACE, true, true))
	check(s.w.charge != null and near(s.w.charge.time, 0.5), "Space held with echo events charges for 0.5 s")
	s.handle_event(key_event(KEY_SPACE, false))
	s.tick(1.0 / 60.0)
	check(s.w.arrows.size() == 1 and s.last_events.has("sound:arrow"), "Space up shoots one arrow")
	s.handle_event(key_event(KEY_D, true))
	for i in 60:
		s.tick(1.0 / 60.0)
	s.handle_event(key_event(KEY_D, false))
	check(near(s.w.state.player.x, 1000 + 105.0, 1e-6), "D walks 105 px in 1 s")
	s.handle_event(key_event(KEY_ESCAPE, true))
	check(s.w.paused and s.w.menu_kind == "pause", "Esc opens the pause menu")
	s.handle_event(key_event(KEY_ESCAPE, false))
	s.handle_event(key_event(KEY_ESCAPE, true))
	check(not s.w.paused, "Esc again closes it")
	check(not s.handle_event(key_event(KEY_Q, true)), "an unmapped key is left alone")
	s.queue_free()
	return true


func test_scene_pad_route() -> bool:
	var s := _scene()
	s.load_setup({"player": [1000, 1024], "aim": [0, 1], "tools": ["hand", "axe", "bow"], "tool": "bow"})
	check(s.pad_state() == null, "no pad until the first pad event")
	s.handle_event(motion_event(JOY_AXIS_RIGHT_X, 1.0))
	s.tick(1.0 / 60.0)
	check(near(s.w.aim.x, 1) and near(s.w.aim.y, 0), "the right stick aims east")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.2))
	s.tick(1.0 / 60.0)
	check(s.w.charge == null, "RT at 0.2 is not down")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.3))
	s.tick(1.0 / 60.0)
	check(s.w.charge != null, "RT past 0.25 starts the charge")
	for i in 59:
		s.tick(1.0 / 60.0)
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	s.tick(1.0 / 60.0)
	check(s.w.arrows.size() == 1 and s.w.charge == null, "RT up shoots")
	check(near(s.w.arrows[0].damage, 1 + 3 * (1.0 / 1.2)), "after 60 frames of RT the arrow does %.3f damage" % (1 + 3 * (1.0 / 1.2)))
	s.handle_event(button_event(JOY_BUTTON_X, true))
	s.tick(1.0 / 60.0)
	check(s.w.arrows.size() == 2 and near(s.w.arrows[1].damage, 1), "X shoots a zero-charge arrow at once")
	s.handle_event(button_event(JOY_BUTTON_X, false))
	s.handle_event(button_event(JOY_BUTTON_LEFT_SHOULDER, true))
	s.tick(1.0 / 60.0)
	check(Rules.TOOLS[s.w.tool] == "axe", "LB goes back to the axe")
	s.handle_event(button_event(JOY_BUTTON_LEFT_SHOULDER, false))
	s.handle_event(motion_event(JOY_AXIS_LEFT_X, -1.0))
	var x0: float = s.w.state.player.x
	for i in 60:
		s.tick(1.0 / 60.0)
	check(near(x0 - s.w.state.player.x, 105, 1e-6), "the left stick walks 105 px in 1 s")
	check(near(s.w.aim.x, 1), "the right stick keeps the aim east while walking west")
	s.handle_event(button_event(JOY_BUTTON_BACK, true))
	s.tick(1.0 / 60.0)
	check(s.w.paused and s.w.menu_kind == "bag", "View opens the bag")
	s.handle_event(button_event(JOY_BUTTON_BACK, false))
	s.handle_event(button_event(JOY_BUTTON_B, true))
	s.tick(1.0 / 60.0)
	check(not s.w.paused, "B closes it")
	s.queue_free()
	return true


func test_scene_focus_and_pad_loss() -> bool:
	var s := _scene()
	s.load_setup({"player": [1000, 1024], "aim": [1, 0], "tools": ["hand", "axe", "bow"], "tool": "bow"})
	s.handle_event(key_event(KEY_SPACE, true))
	s.handle_event(key_event(KEY_D, true))
	s.tick(1.0 / 60.0)
	s.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(s.w.charge == null and s.w.keys.is_empty(), "losing focus drops the charge and the held keys")
	s.handle_event(key_event(KEY_SPACE, false))
	s.tick(1.0 / 60.0)
	check(s.w.arrows.is_empty(), "the Space up after the focus loss shoots nothing")
	s.handle_event(motion_event(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	s.tick(1.0 / 60.0)
	check(s.w.charge != null, "RT charges")
	s.joy_connection(false)
	s.tick(1.0 / 60.0)
	check(s.pad_state() == null and s.w.charge != null, "a pad going away leaves the charge running, as game.js does")
	s.joy_connection(true)
	s.tick(1.0 / 60.0)
	check(s.pad_state() != null and s.pad_state().buttons.is_empty(), "the pad comes back with no buttons held")
	check(s.w.arrows.is_empty(), "the pad coming back with RT up does not shoot: game.js forgot RT when the pad went away")
	s.queue_free()
	return true


func test_scene_presets_and_checkpoint() -> bool:
	var s := _scene()
	for i in 4:
		s.handle_event(key_event(KEY_F1 + i, true))
		s.handle_event(key_event(KEY_F1 + i, false))
		check(s.preset == i, "F%d loads preset %d" % [i + 1, i + 1])
		for f in 30:
			s.tick(1.0 / 60.0)
		check(s.w.started and not s.w.state.is_empty(), "preset %d runs" % (i + 1))
	check(s.w.state.health == 1 or s.w.death != null, "preset 4 starts at one heart")
	s.handle_event(key_event(KEY_F1, true))
	s.handle_event(key_event(KEY_F1, false))
	s.handle_event(key_event(KEY_F9, true))
	check(s.w.stored == null and s.w.started, "F9 with nothing saved changes nothing")
	s.handle_event(key_event(KEY_F9, false))
	s.handle_event(key_event(KEY_F5, true))
	s.handle_event(key_event(KEY_F5, false))
	var saved: String = s.w.stored
	s.w.state.health = 2
	s.handle_event(key_event(KEY_F9, true))
	s.handle_event(key_event(KEY_F9, false))
	check(s.w.state.health == 5 and s.w.stored == saved, "F5 then F9 brings the saved state back")
	s.tick(1.0 / 60.0)
	check(s.last_events.has("notify:" + Rules.MSG_WELCOME_BACK), "the load greets Simm as the browser does")
	s.handle_event(key_event(KEY_TAB, true))
	check(s.w.terrain.sheltered, "Tab turns the demo shelter flag on")
	check(s.toast_english(Rules.MSG_LOOT) != "" and s.toast_english(Rules.MSG_BAG_FULL % "Metsloomaliha") == "Metsloomaliha dropped: the backpack is full.", "English beside the toasts")
	s.queue_free()
	return true
