extends SceneTree
## GAME-004 headless tests. From gameplay/GAME-004 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Policy := preload("res://step_policy.gd")
const Terrain := preload("res://fixtures/terrain.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const Progress := preload("res://fixtures/progress.gd")
const Controller := preload("res://demo/step_controller.gd")
const DemoScene := preload("res://demo/step_demo.tscn")

const TESTS := [
	"test_module_contract",
	"test_allowance_table",
	"test_ranks_on_ledges",
	"test_walking_and_descent",
	"test_ledge_hint_timing",
	"test_second_rise_in_one_jump",
	"test_origin_fixed_at_takeoff",
	"test_expiry",
	"test_no_new_jump_mid_jump",
	"test_target_precedence",
	"test_target_range_and_levels",
	"test_action_cooldown",
	"test_boat",
	"test_obstacles_water_edges",
	"test_diagonal_axis_order",
	"test_input_vector_and_speed",
	"test_camera_rotation",
	"test_cave_ignores_levels",
	"test_pause_keeps_timer_running",
	"test_no_point_spending",
	"test_random_invariants",
	"test_injected_checks_only",
	"test_prompts_et_en",
	"test_fixture_consistency",
	"test_strings_et_en",
	"test_scene_fresh_press_versus_hold",
	"test_scene_keyboard_path",
	"test_scene_pad_path",
]

var _checks := 0
var _failures := 0
var _current := ""
var _now := 0.0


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
	print("GAME-004: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func near(a: float, b: float, eps := 0.0001) -> bool:
	return absf(a - b) <= eps


## Runs frames in browser update() order: tick first, then move.
func sim(t, b: Dictionary, input: Vector2, frames: int, leap: int, dt := 1.0 / 60.0) -> Array:
	var out: Array = []
	for i in frames:
		_now += dt
		Policy.tick(b, dt)
		out.append(Policy.move(b, input, dt, leap, _now, t.height_at, t.obstruction_at))
	return out


func lv(t, b: Dictionary) -> int:
	return t.level_of(Terrain.cell(b.pos))


func at(id: String, pos: Vector2, place := Policy.OUTSIDE, boat := false) -> Dictionary:
	return Policy.new_body(pos, place, boat)


func ctl_on(id: String, progress := {}) -> RefCounted:
	var c = Controller.new()
	if not progress.is_empty():
		c.progress = progress
	c.load_scenario(id)
	return c


# ------------------------------------------------------------------ module

func test_module_contract() -> bool:
	var src := FileAccess.get_file_as_string("res://step_policy.gd")
	check(src.length() > 0, "module source readable")
	var code := ""
	for line in src.split("\n"):
		var cut := line.find("#")
		code += (line.substr(0, cut) if cut >= 0 else line) + "\n"
	for line in code.split("\n"):
		check(not line.begins_with("var "), "no module state: " + line)
		check(not line.begins_with("func "), "static functions only: " + line)
	for banned in ["Input.", "InputMap", "OS.", "FileAccess", "ResourceSaver", "ConfigFile", "Engine.", "get_tree", "Time.", "randi", "randf", "Node", "preload", "load("]:
		check(code.find(banned) < 0, "module does not use " + banned)
	check(code.begins_with("extends RefCounted"), "module extends RefCounted")
	check(Policy.JUMP_SECONDS == 0.65, "jump lasts 0.65 s (src/game.js:61)")
	check(Policy.LEDGE_HINT_SECONDS == 1.2, "ledge hint lasts 1.2 s (src/game.js:499)")
	check(Policy.WALK_PX_PER_S == 105.0 and Policy.BOAT_PX_PER_S == 85.0, "speeds 105 and 85 px/s")
	check(Policy.SPEED_EFFECT == 1.5, "speed effect x1.5")
	check(Policy.STICK_DEADZONE == 0.18, "stick deadzone 0.18")
	check(Policy.LEAP_MAX == 2 and Progress.NODES.leap.max == 2, "Leap max 2 (src/model.js:73)")
	check(Progress.NODES.leap.requires == "gather", "Leap needs Gathering")
	check(Policy.COLLECT_COOLDOWN == 0.28 and Policy.ATTACK_COOLDOWN == 0.35, "cooldowns 0.28 and 0.35")
	check(Policy.RANGE.resource == 45.0 / 32.0 and Policy.RANGE.drop == 40.0 / 32.0, "target ranges 45 and 40 px")
	check(Policy.TILE_PX == 32.0, "one tile is 32 browser px")
	return true


func test_allowance_table() -> bool:
	var h := func(p: Vector2) -> int: return floori(p.x)
	for origin in 6:
		for leap in 3:
			check(Policy.allowance(origin, leap) == origin + 1 + leap, "allowance %d+1+%d" % [origin, leap])
			var b := Policy.new_body(Vector2(origin + 0.5, 0.5))
			check(Policy.try_jump(b, h), "jump starts on level %d" % origin)
			check(b.jump_origin == origin, "origin stored at takeoff")
			for target in range(0, origin + 5):
				var to := Vector2(target + 0.5, 0.5)
				var want: bool = target <= origin + 1 + leap
				check(Policy.can_step(b, to, leap, h) == want, "jumping origin %d leap %d onto %d: %s" % [origin, leap, target, want])
			check(Policy.can_step(b, Vector2(origin + 1 + leap + 0.5, 0.5), leap, h), "exact upper bound allowed")
			check(not Policy.can_step(b, Vector2(origin + 2 + leap + 0.5, 0.5), leap, h), "one over the bound refused")
			var w := Policy.new_body(Vector2(origin + 0.5, 0.5))
			for target in range(0, origin + 5):
				check(Policy.can_step(w, Vector2(target + 0.5, 0.5), leap, h) == (target <= origin), "walking on %d onto %d" % [origin, target])
	return true


func test_ranks_on_ledges() -> bool:
	var rows := {1: 1.5, 2: 4.5, 3: 7.5, 4: 10.5}
	for leap in 3:
		for band in [1, 2, 3, 4]:
			var t = Scenarios.terrain("ledges")
			var b := Policy.new_body(Vector2(4.6, rows[band]))
			check(lv(t, b) == 0, "start on the floor")
			check(Policy.try_jump(b, t.height_at), "jump starts")
			var rec := sim(t, b, Vector2(1, 0), 24, leap)
			var reach: bool = band <= 1 + leap
			check((lv(t, b) == band) == reach, "rank %d onto level %d: %s" % [leap, band, reach])
			if not reach:
				check(b.pos.x < 5.0, "stays below the ledge")
				check(rec.any(func(r): return r.x == Policy.S_LEDGE), "refusal is a ledge")
				check(Policy.hint_active(b, _now), "ledge hint shows")
			# Walking into the same ledge never climbs.
			var w := Policy.new_body(Vector2(4.6, rows[band]))
			sim(t, w, Vector2(1, 0), 30, leap)
			check(lv(t, w) == 0 and w.pos.x < 5.0, "walking does not climb level %d with rank %d" % [band, leap])
	return true


func test_walking_and_descent() -> bool:
	var t = Scenarios.terrain("walk_down")
	var b: Dictionary = Scenarios.body("walk_down")
	check(lv(t, b) == 2, "start on the level 2 plateau")
	var rec := sim(t, b, Vector2(1, 0), 60, 0)
	check(lv(t, b) == 0, "walked down two levels in one step")
	check(not rec.any(func(r): return r.x == Policy.S_LEDGE), "descent is never a ledge")
	check(b.jumps == 0, "no jump used")
	# Back up: refused.
	b.pos = Vector2(6.3, 4.5)
	rec = sim(t, b, Vector2(-1, 0), 30, 2)
	check(b.pos.x >= 6.0 and lv(t, b) == 0, "walking up two levels is refused even with Leap 2")
	check(rec.back().x == Policy.S_LEDGE, "the refusal is a ledge")
	# Same level: free walking on the plateau.
	var p := Policy.new_body(Vector2(0.5, 0.5))
	rec = sim(t, p, Vector2(1, 1), 60, 0)
	check(lv(t, p) == 2 and not rec.any(func(r): return r.x != Policy.S_OK or r.y != Policy.S_OK), "same level walking is never refused")
	# One level up while walking: refused; descent of every size allowed.
	var h := func(q: Vector2) -> int: return floori(q.x)
	for here in 5:
		var w := Policy.new_body(Vector2(here + 0.5, 0.5))
		for target in 6:
			check(Policy.can_step(w, Vector2(target + 0.5, 0.5), 2, h) == (target <= here), "walk %d to %d" % [here, target])
	# The low level 1 strip: walking refused, a jump with rank 0 climbs it.
	var s := Policy.new_body(Vector2(8.6, 5.5))
	sim(t, s, Vector2(1, 0), 20, 0)
	check(lv(t, s) == 0, "walking onto +1 refused")
	Policy.try_jump(s, t.height_at)
	sim(t, s, Vector2(1, 0), 12, 0)
	check(lv(t, s) == 1, "a rank 0 jump climbs +1")
	return true


func test_ledge_hint_timing() -> bool:
	var t = Scenarios.terrain("ledges")
	var b := Policy.new_body(Vector2(4.95, 1.5))
	check(not Policy.hint_active(b, 0.0), "no hint at the start")
	var r := Policy.move(b, Vector2(1, 0), 1.0 / 60.0, 0, 10.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_LEDGE, "ledge refusal")
	check(near(b.hint_until, 11.2), "hint until now + 1.2 s")
	check(Policy.hint_active(b, 11.19), "hint still on at 1.19 s")
	check(not Policy.hint_active(b, 11.2), "hint off at 1.2 s")
	Policy.move(b, Vector2(1, 0), 1.0 / 60.0, 0, 11.0, t.height_at, t.obstruction_at)
	check(near(b.hint_until, 12.2), "holding into the ledge renews the hint")
	var w := Policy.new_body(Vector2(1.5, 0.5))
	Policy.move(w, Vector2(1, 0), 1.0 / 60.0, 0, 5.0, t.height_at, t.obstruction_at)
	check(w.hint_until == 0.0, "an allowed step does not start the hint")
	return true


func test_second_rise_in_one_jump() -> bool:
	var t = Scenarios.terrain("second_rise")
	# Rank 1: 0 -> 1 -> 2 in one jump.
	var b := Policy.new_body(Vector2(4.9, 2.5))
	Policy.try_jump(b, t.height_at)
	var seen: Array = []
	for i in 30:
		sim(t, b, Vector2(1, 0), 1, 1)
		if seen.is_empty() or seen.back() != lv(t, b):
			seen.append(lv(t, b))
	check(same(seen, [0, 1, 2]), "rank 1 rises 0, 1, 2 in one jump: %s" % [seen])
	check(b.jumps == 1, "one jump only")
	# Rank 0: rises to 1, then the second rise is refused while still jumping.
	var z := Policy.new_body(Vector2(4.9, 2.5))
	Policy.try_jump(z, t.height_at)
	var refused_while_jumping := false
	for i in 30:
		var r: Dictionary = sim(t, z, Vector2(1, 0), 1, 0)[0]
		if r.x == Policy.S_LEDGE and Policy.is_jumping(z):
			refused_while_jumping = true
	check(lv(t, z) == 1, "rank 0 stops on level 1")
	check(refused_while_jumping, "the second rise was refused during the same jump")
	check(z.jump_origin == 0, "origin stayed at the takeoff level")
	# After landing, a new jump from level 1 climbs to 2.
	sim(t, z, Vector2.ZERO, 40, 0)
	check(not Policy.is_jumping(z), "first jump over")
	Policy.try_jump(z, t.height_at)
	check(z.jump_origin == 1, "new origin is level 1")
	sim(t, z, Vector2(1, 0), 20, 0)
	check(lv(t, z) == 2, "second jump climbs to 2")
	# Rank 2 on the lower stairs: 0 -> 1 -> 2 -> 3 in one jump from the edge.
	var r2 := Policy.new_body(Vector2(4.97, 7.5))
	Policy.try_jump(r2, t.height_at)
	var top := 0
	for i in 40:
		sim(t, r2, Vector2(1, 0), 1, 2)
		if Policy.is_jumping(r2):
			top = maxi(top, lv(t, r2))
	check(top == 3 and r2.jumps == 1, "rank 2 reaches level 3 within one jump")
	# Rank 1 on the lower stairs stops at 2.
	var r1 := Policy.new_body(Vector2(4.97, 7.5))
	Policy.try_jump(r1, t.height_at)
	sim(t, r1, Vector2(1, 0), 40, 1)
	check(lv(t, r1) == 2, "rank 1 stops on level 2 of the 0-1-2-3 stairs")
	return true


func test_origin_fixed_at_takeoff() -> bool:
	var t = Terrain.new(["1102"], ["...."])
	var b := Policy.new_body(Vector2(1.9, 0.5))
	Policy.try_jump(b, t.height_at)
	check(b.jump_origin == 1, "takeoff on level 1")
	sim(t, b, Vector2(1, 0), 30, 0)
	check(lv(t, b) == 2, "down to 0 and up to 2 in one jump: the allowance still counts from 1")
	var c := Policy.new_body(Vector2(2.5, 0.5))
	Policy.try_jump(c, t.height_at)
	sim(t, c, Vector2(1, 0), 30, 0)
	check(lv(t, c) == 0 and c.pos.x < 3.0, "a jump from level 0 does not reach 2")
	# The origin is not re-read during the jump.
	var d := Policy.new_body(Vector2(1.9, 0.5))
	Policy.try_jump(d, t.height_at)
	sim(t, d, Vector2(1, 0), 10, 0)
	check(lv(t, d) == 0 and d.jump_origin == 1, "origin stays 1 on lower ground")
	check(Policy.ceiling(d, 0, t.height_at) == 2, "ceiling uses the stored origin")
	return true


func test_expiry() -> bool:
	var t = Scenarios.terrain("ledges")
	var b := Policy.new_body(Vector2(4.6, 1.5))
	Policy.try_jump(b, t.height_at)
	check(near(b.jump, 0.65), "timer starts at 0.65")
	Policy.tick(b, 0.64)
	check(Policy.is_jumping(b), "still jumping after 0.64 s")
	Policy.tick(b, 0.02)
	check(b.jump == 0.0, "timer clamps at 0")
	check(not Policy.is_jumping(b), "jump over after 0.66 s")
	check(Policy.ceiling(b, 2, t.height_at) == 0, "walking ceiling again")
	sim(t, b, Vector2(1, 0), 20, 2)
	check(lv(t, b) == 0, "an expired jump does not climb")
	for fps in [30, 60]:
		var f := Policy.new_body(Vector2(1.5, 0.5))
		Policy.try_jump(f, t.height_at)
		var frames := 0
		for i in 100:
			Policy.tick(f, 1.0 / fps)
			if Policy.is_jumping(f):
				frames += 1
		if fps == 30:
			check(frames == 19, "19 jumping frames at 30 fps (tick before move)")
		else:
			check(frames >= 38 and frames <= 39, "38 or 39 jumping frames at 60 fps")
	# Waiting out the jump before moving: refused.
	var w := Policy.new_body(Vector2(4.6, 1.5))
	Policy.try_jump(w, t.height_at)
	sim(t, w, Vector2.ZERO, 40, 0)
	sim(t, w, Vector2(1, 0), 20, 0)
	check(lv(t, w) == 0, "jump spent standing still does not help later")
	return true


func test_no_new_jump_mid_jump() -> bool:
	var t = Scenarios.terrain("second_rise")
	var b := Policy.new_body(Vector2(4.9, 2.5))
	check(Policy.press(b, Policy.K_JUMP, false, 0.0, t.height_at) == Policy.P_JUMP, "F starts a jump")
	sim(t, b, Vector2(1, 0), 10, 0)
	check(lv(t, b) == 1, "climbed to 1")
	var left: float = b.jump
	check(Policy.press(b, Policy.K_JUMP, false, 0.0, t.height_at) == Policy.P_REFUSED, "F mid-jump is refused")
	check(Policy.press(b, Policy.K_INTERACT, false, 0.0, t.height_at) == Policy.P_REFUSED, "E mid-jump is refused")
	check(b.jump == left and b.jumps == 1 and b.jump_origin == 0, "timer, count and origin unchanged")
	sim(t, b, Vector2.ZERO, 40, 0)
	check(Policy.press(b, Policy.K_JUMP, false, 0.0, t.height_at) == Policy.P_JUMP, "a new jump after landing")
	check(b.jump_origin == 1 and b.jumps == 2, "the new origin is the new level")
	return true


func test_target_precedence() -> bool:
	var c = ctl_on("targets")
	c.body.pos = Vector2(5.5, 3.5)
	check(not c.current_target().is_empty(), "tree at the foot is a target")
	check(c.press(Policy.K_INTERACT) == Policy.P_TARGET, "E uses the tree")
	check(c.body.jumps == 0 and not Policy.is_jumping(c.body), "no jump with a target")
	check(c.last_target.what == "tree", "the tree was used")
	check(c.press(Policy.K_JUMP) == Policy.P_JUMP, "F still jumps with a target in range")
	# Bush on the ledge above: not a target from below, so E jumps.
	var d = ctl_on("targets")
	d.body.pos = Vector2(6.5, 8.5)
	check(d.current_target().is_empty(), "bush one level up is not a target")
	check(d.press(Policy.K_INTERACT) == Policy.P_JUMP, "E jumps under the bush")
	for i in 20:
		d.frame(1.0 / 60.0, Vector2(1, 0))
	check(d.terrain.level_of(Terrain.cell(d.body.pos)) == 1, "climbed beside the bush")
	check(String(d.current_target().get("what", "")) == "berries", "on the same level the bush becomes a target")
	for i in 40:
		d.frame(1.0 / 60.0, Vector2.ZERO)
	check(d.press(Policy.K_INTERACT) == Policy.P_TARGET, "E now gathers")
	return true


func test_target_range_and_levels() -> bool:
	var t = Scenarios.terrain("targets")
	var tree := Vector2(6.5, 3.5)
	var r: float = Policy.RANGE.resource
	var edge := Policy.new_body(Vector2(6.5 - r, 3.5))
	check(not Policy.target_counts(edge, tree, "resource", t.height_at), "exactly at range is out (d < range)")
	var inside := Policy.new_body(Vector2(6.5 - r + 0.001, 3.5))
	check(Policy.target_counts(inside, tree, "resource", t.height_at), "just inside range is in")
	var above := Policy.new_body(Vector2(7.5, 3.5))
	check(t.level_of(Vector2i(7, 3)) == 1, "standing one level above the tree")
	check(not Policy.target_counts(above, tree, "resource", t.height_at), "a target one level below does not count")
	var cave := Policy.new_body(Vector2(7.5, 3.5), Policy.CAVE)
	check(Policy.target_counts(cave, tree, "resource", t.height_at), "in a cave the level is not compared")
	check(Policy.target_counts(inside, tree, "drop", t.height_at) == (inside.pos.distance_to(tree) < 40.0 / 32.0), "drop range 40 px")
	check(not Policy.target_counts(inside, tree, "unknown", t.height_at), "unknown kind has no range")
	return true


func test_action_cooldown() -> bool:
	var c = ctl_on("targets")
	c.body.pos = Vector2(5.5, 3.5)
	check(c.press(Policy.K_INTERACT) == Policy.P_TARGET, "collect")
	check(near(c.cooldown, 0.28), "collect sets 0.28 s")
	c.body.pos = Vector2(1.5, 1.5)
	check(c.current_target().is_empty(), "moved away from the tree")
	check(c.press(Policy.K_INTERACT) == Policy.P_IGNORED, "E during the cooldown does nothing, not even a jump")
	check(c.body.jumps == 0, "no jump")
	check(c.press(Policy.K_JUMP) == Policy.P_JUMP, "F jumps during the cooldown")
	for i in 60:
		c.frame(1.0 / 60.0, Vector2.ZERO)
	check(c.cooldown == 0.0, "cooldown over")
	check(c.press(Policy.K_INTERACT) == Policy.P_JUMP, "E jumps again with no target")
	var s = ctl_on("ledges")
	check(s.swing(), "swing")
	check(near(s.cooldown, 0.35), "swing sets 0.35 s")
	s.frame(0.1, Vector2.ZERO)
	check(not s.swing(), "no second swing during the cooldown")
	check(near(s.cooldown, 0.25), "cooldown not reset by the refused swing")
	check(s.press(Policy.K_INTERACT) == Policy.P_IGNORED, "E ignored after a swing")
	return true


func test_boat() -> bool:
	var c = ctl_on("boat")
	check(c.body.in_boat, "starts in the boat")
	check(c.press(Policy.K_JUMP) == Policy.P_REFUSED, "F does not jump in a boat")
	check(c.body.jump == 0.0 and c.body.jumps == 0, "no jump timer in a boat")
	check(c.press(Policy.K_INTERACT) == Policy.P_TARGET, "E has a target in a boat")
	check(c.last_target.kind == "boatExit", "the target is going ashore")
	check(c.prompt() == "A / E · Astu kaldale", "boat prompt ET")
	c.toggle_language()
	check(c.prompt() == "A / E · Go ashore", "boat prompt EN")
	var start: Vector2 = c.body.pos
	c.frame(0.1, Vector2(1, 0))
	check(near(c.body.pos.x - start.x, 85.0 / 32.0 * 0.1), "boat speed 85 px/s")
	for i in 120:
		c.frame(1.0 / 60.0, Vector2(1, 0))
	check(c.body.pos.x < 7.0, "land stops the boat")
	check(c.last_move.x == Policy.S_BLOCKED, "land is an obstruction, not a ledge")
	check(not Policy.hint_active(c.body, c.elapsed), "no ledge hint for the boat")
	var t = c.terrain
	var b := Policy.new_body(Vector2(3.5, 5.5), Policy.OUTSIDE, true)
	check(Policy.is_blocked(b, Vector2(9.5, 9.5), t.obstruction_at), "a boat cannot enter lake water")
	check(Policy.is_blocked(b, Vector2(-0.5, 5.5), t.obstruction_at), "map edge blocks a boat")
	check(not Policy.is_blocked(b, Vector2(0.5, 5.5), t.obstruction_at), "sea is open to a boat")
	var f := Policy.new_body(Vector2(7.5, 5.5))
	check(Policy.is_blocked(f, Vector2(6.5, 5.5), t.obstruction_at), "on foot the sea blocks")
	check(not Policy.try_jump(b, t.height_at), "try_jump refuses in a boat")
	return true


func test_obstacles_water_edges() -> bool:
	var t = Scenarios.terrain("water")
	var b := Policy.new_body(Vector2(2.5, 5.5))
	var rec := sim(t, b, Vector2(1, 0), 30, 2)
	check(b.pos.x < 3.0, "pond blocks on foot")
	check(rec.back().x == Policy.S_BLOCKED, "water is an obstruction")
	check(b.hint_until == 0.0, "no ledge hint at water")
	# Hut on level 1: blocked wins over the ledge, so no hint.
	var h := Policy.new_body(Vector2(7.5, 2.5))
	Policy.try_jump(h, t.height_at)
	rec = sim(t, h, Vector2(1, 0), 20, 2)
	check(h.pos.x < 8.0 and rec.back().x == Policy.S_BLOCKED, "solid hut blocks even during a jump")
	var w := Policy.new_body(Vector2(7.5, 2.5))
	rec = sim(t, w, Vector2(1, 0), 20, 0)
	check(rec.back().x == Policy.S_BLOCKED and w.hint_until == 0.0, "the hut on a higher level is blocked, not a ledge")
	# Trees do not block.
	var tr_ := Policy.new_body(Vector2(7.5, 8.5))
	sim(t, tr_, Vector2(1, 0), 60, 0)
	check(tr_.pos.x > 10.0, "walked through two trees")
	# Map edge.
	var e := Policy.new_body(Vector2(0.3, 1.5))
	rec = sim(t, e, Vector2(-1, 0), 20, 0)
	check(e.pos.x >= 0.0 and rec.back().x == Policy.S_BLOCKED, "map edge blocks")
	check(t.obstruction_at(Vector2(-0.1, 1.5)) == Policy.O_EDGE, "outside the grid is the edge")
	check(t.obstruction_at(Vector2(12.1, 1.5)) == Policy.O_EDGE, "both sides")
	return true


func test_diagonal_axis_order() -> bool:
	var t = Scenarios.terrain("corner")
	var dt := 1.0 / 30.0
	var d := 105.0 / 32.0 * dt / sqrt(2.0)
	# Case A: x first, then y from the new x.
	var a := Policy.new_body(Vector2(2.95, 2.95))
	var r := Policy.move(a, Vector2(1, 1), dt, 0, 1.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_OK and r.y == Policy.S_OK, "both axes allowed")
	check(near(a.pos.x, 2.95 + d) and near(a.pos.y, 2.95 + d), "moved diagonally to (%.4f, %.4f)" % [a.pos.x, a.pos.y])
	var y_first := Policy.new_body(Vector2(2.95, 2.95))
	check(not Policy.can_step(y_first, Vector2(2.95, 2.95 + d), 0, t.height_at), "y first from the old x would hit the level 1 cell")
	# Case B: x refused by a ledge, y still moves.
	var b := Policy.new_body(Vector2(6.95, 2.5))
	r = Policy.move(b, Vector2(1, 1), dt, 0, 1.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_LEDGE and r.y == Policy.S_OK, "slides along the ledge")
	check(near(b.pos.x, 6.95) and near(b.pos.y, 2.5 + d), "only y moved")
	check(Policy.hint_active(b, 1.5), "the x refusal starts the hint")
	# Case C: x allowed, then y refused from the new x.
	var c := Policy.new_body(Vector2(1.95, 2.95))
	r = Policy.move(c, Vector2(1, 1), dt, 0, 1.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_OK and r.y == Policy.S_LEDGE, "y refused after x moved into the column of the level 1 cell")
	check(near(c.pos.x, 1.95 + d) and near(c.pos.y, 2.95), "only x moved")
	return true


func test_input_vector_and_speed() -> bool:
	check(Policy.input_vector(false, true, false, true, Vector2.ZERO) == Vector2(1, 1), "right and down")
	check(Policy.input_vector(true, true, false, false, Vector2.ZERO) == Vector2.ZERO, "left and right cancel")
	check(Policy.input_vector(false, false, false, false, Vector2(0.179, -0.179)) == Vector2.ZERO, "under 0.18 is inside the deadzone")
	check(Policy.input_vector(false, false, false, false, Vector2(0.181, -0.181)).is_equal_approx(Vector2(0.181, -0.181)), "over 0.18 counts")
	check(Policy.input_vector(false, false, false, false, Vector2(0.1, 0.9)) == Vector2(0, 0.9), "each axis has its own deadzone")
	check(Policy.input_vector(false, true, false, false, Vector2(0.5, 0)) == Vector2(1.5, 0), "keys and stick add up")
	var t = Scenarios.terrain("cave")
	var dt := 0.1
	for case in [[Vector2(1, 0), 1.0], [Vector2(1, 1), 1.0], [Vector2(1.5, 0), 1.0], [Vector2(0.5, 0.5), sqrt(0.5)], [Vector2(0.3, 0), 0.3]]:
		var b := Policy.new_body(Vector2(7.5, 5.5), Policy.CAVE)
		var start: Vector2 = b.pos
		Policy.move(b, case[0], dt, 0, 0.0, t.height_at, t.obstruction_at)
		check(near(b.pos.distance_to(start), 105.0 / 32.0 * dt * case[1]), "input %s moves %.4f tiles" % [case[0], 105.0 / 32.0 * dt * case[1]])
	var s := Policy.new_body(Vector2(7.5, 5.5), Policy.CAVE)
	Policy.move(s, Vector2(1, 0), dt, 0, 0.0, t.height_at, t.obstruction_at, true)
	check(near(s.pos.x - 7.5, 105.0 * 1.5 / 32.0 * dt), "speed effect x1.5")
	var still := Policy.new_body(Vector2(7.5, 5.5))
	var r := Policy.move(still, Vector2.ZERO, dt, 0, 0.0, t.height_at, t.obstruction_at)
	check(not r.moved and r.x == "" and still.hint_until == 0.0, "no input, no step checks")
	return true


func test_camera_rotation() -> bool:
	var v := Vector2(1, 0)
	check(Policy.rotate_vector(v, 0) == Vector2(1, 0), "q0")
	check(Policy.rotate_vector(v, 1) == Vector2(0, 1), "q1")
	check(Policy.rotate_vector(v, 2) == Vector2(-1, 0), "q2")
	check(Policy.rotate_vector(v, 3) == Vector2(0, -1), "q3")
	check(Policy.rotate_vector(v, -1) == Policy.rotate_vector(v, 3), "-1 is 3")
	check(Policy.rotate_vector(Vector2(0, 1), 1) == Vector2(-1, 0), "q1 of (0, 1)")
	var t = Scenarios.terrain("cave")
	for cam in 4:
		var b := Policy.new_body(Vector2(7.5, 5.5))
		b.camera = cam
		Policy.move(b, Vector2(0, -1), 0.1, 0, 0.0, t.height_at, t.obstruction_at)
		var moved: Vector2 = (b.pos - Vector2(7.5, 5.5)).normalized()
		var want := Policy.rotate_vector(Vector2(0, -1), -cam)
		check(moved.distance_to(want) < 0.001, "view %d: up moves along %s" % [cam, want])
	var c := Policy.new_body(Vector2(7.5, 5.5), Policy.CAVE)
	c.camera = 1
	Policy.move(c, Vector2(0, -1), 0.1, 0, 0.0, t.height_at, t.obstruction_at)
	check(near(c.pos.x, 7.5) and c.pos.y < 5.5, "no turning in a cave")
	var k = ctl_on("cave")
	check(not k.rotate_camera(1) and k.body.camera == 0, "the view does not turn in a cave")
	var o = ctl_on("ledges")
	check(o.rotate_camera(1) and o.body.camera == 1, "turns outside")
	check(o.rotate_camera(-1) and o.rotate_camera(-1) and o.body.camera == 3, "wraps to 3")
	return true


func test_cave_ignores_levels() -> bool:
	var t = Scenarios.terrain("ledges")
	for row in [1.5, 4.5, 7.5, 10.5]:
		var b := Policy.new_body(Vector2(4.6, row), Policy.CAVE)
		var rec := sim(t, b, Vector2(1, 0), 20, 0)
		check(b.pos.x > 5.0, "cave walks onto the level %d cells" % t.level_of(Vector2i(6, int(row))))
		check(not rec.any(func(r): return r.x == Policy.S_LEDGE) and b.hint_until == 0.0, "no ledge in a cave")
	var c = Scenarios.terrain("cave")
	var w := Policy.new_body(Vector2(5.5, 1.5), Policy.CAVE)
	var rec2 := sim(c, w, Vector2(1, 0), 20, 0)
	check(w.pos.x < 6.0 and rec2.back().x == Policy.S_BLOCKED, "cave wall blocks")
	var e := Policy.new_body(Vector2(0.2, 5.5), Policy.CAVE)
	sim(c, e, Vector2(-1, 0), 10, 0)
	check(e.pos.x >= 0.0, "cave edge blocks")
	var j := Policy.new_body(Vector2(1.5, 1.5), Policy.CAVE)
	check(Policy.try_jump(j, c.height_at), "a jump starts in a cave as in 0.6")
	return true


func test_pause_keeps_timer_running() -> bool:
	var c = ctl_on("ledges")
	c.body.pos = Vector2(4.6, 1.5)
	check(c.press(Policy.K_JUMP) == Policy.P_JUMP, "jump")
	c.toggle_pause()
	var pos: Vector2 = c.body.pos
	for i in 42:
		c.frame(1.0 / 60.0, Vector2(1, 0))
	check(c.body.pos == pos, "no movement while paused")
	check(c.body.jump == 0.0, "the jump timer ran out during the pause")
	check(c.press(Policy.K_JUMP) == "paused" and c.press(Policy.K_INTERACT) == "paused", "presses do nothing while paused")
	check(c.body.jumps == 1, "no jump started while paused")
	check(not c.rotate_camera(1), "no view turn while paused")
	check(not c.view().prompt_visible, "prompt hidden while paused")
	c.toggle_pause()
	for i in 20:
		c.frame(1.0 / 60.0, Vector2(1, 0))
	check(c.terrain.level_of(Terrain.cell(c.body.pos)) == 0, "after the pause the ledge is refused")
	# The hint also runs out during a pause.
	check(c.view().hint, "hint on")
	c.toggle_pause()
	for i in 80:
		c.frame(1.0 / 60.0, Vector2.ZERO)
	c.toggle_pause()
	check(not c.view().hint, "hint ran out during the pause")
	return true


func test_no_point_spending() -> bool:
	var p := Progress.make(3)
	check(not Progress.can_upgrade(p, "leap"), "Leap needs Gathering first")
	check(Progress.spend_next(p) == "gather" and p.points == 2, "one point on Gathering")
	check(Progress.spend_next(p) == "leap" and p.points == 1, "first point on Leap")
	check(Progress.spend_next(p) == "leap" and p.points == 0, "second point on Leap")
	check(Progress.rank(p, "leap") == 2 and Progress.rank(p, "gather") == 1, "the PC split: Gathering 1, Leap 2")
	check(Progress.spend_next(p) == "" and p.points == 0, "no points left")
	var full := Progress.make(5, 1, 2)
	check(not Progress.can_upgrade(full, "leap"), "Leap stops at 2")
	check(Progress.spend_next(full) == "", "the spend key does not raise Gathering past the first rank")
	check(not Progress.upgrade(full, "unknown"), "unknown skill")
	# Walking, jumping, targets and loads never touch progress.
	var rng := RandomNumberGenerator.new()
	rng.seed = 4004
	for leap in 3:
		var start := Progress.make(7, 1, leap)
		start.level = 4
		start.xp = 33
		var c = ctl_on("ledges", start.duplicate(true))
		for id in Scenarios.ORDER:
			c.load_scenario(id)
			for i in 300:
				var dir := Vector2(rng.randi_range(-1, 1), rng.randi_range(-1, 1))
				c.frame(1.0 / 60.0, dir)
				if rng.randf() < 0.08:
					c.press(Policy.K_INTERACT if rng.randf() < 0.5 else Policy.K_JUMP)
				if rng.randf() < 0.02:
					c.swing()
			c.reset_position()
		check(same(c.progress, start), "rank %d: points, ranks, level and XP unchanged after play" % leap)
	return true


func test_random_invariants() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6505
	var frames := 0
	for id in Scenarios.ORDER:
		for leap in 3:
			for run in 6:
				var t = Scenarios.terrain(id)
				var b: Dictionary = Scenarios.body(id)
				var dt: float = [1.0 / 30.0, 1.0 / 60.0, 1.0 / 144.0][run % 3]
				var dir := Vector2.ZERO
				for i in 400:
					frames += 1
					if rng.randf() < 0.1:
						dir = Vector2(rng.randf_range(-1.2, 1.2), rng.randf_range(-1.2, 1.2))
					if rng.randf() < 0.05:
						var before_jumps: int = b.jumps
						var was: bool = Policy.is_jumping(b)
						var ok := Policy.try_jump(b, t.height_at)
						check(ok == (not was and not b.in_boat), "%s: jump starts only when not jumping and not in a boat" % id)
						if ok:
							check(b.jumps == before_jumps + 1 and b.jump_origin == lv(t, b), "%s: origin is the takeoff level" % id)
					_now += dt
					Policy.tick(b, dt)
					var l0 := lv(t, b)
					var jumping := Policy.is_jumping(b)
					var r := Policy.move(b, dir, dt, leap, _now, t.height_at, t.obstruction_at)
					var l1 := lv(t, b)
					var o := String(t.obstruction_at(b.pos))
					if b.place == Policy.OUTSIDE:
						if not jumping:
							check(l1 <= l0, "%s: walking never rises (%d to %d)" % [id, l0, l1])
						else:
							check(l1 <= int(b.jump_origin) + 1 + leap, "%s: a jump never passes origin + 1 + Leap" % id)
					if b.in_boat:
						check(o == Policy.O_SEA, "%s: a boat stays on the sea" % id)
					else:
						check(o == Policy.O_FREE, "%s: never inside water, a wall or past the edge" % id)
					if r.x == Policy.S_LEDGE or r.y == Policy.S_LEDGE:
						check(near(b.hint_until, _now + 1.2), "%s: a ledge refusal starts the hint" % id)
	check(frames == 8 * 3 * 6 * 400, "ran %d frames" % frames)
	return true


func test_injected_checks_only() -> bool:
	var t = Terrain.new(["0100"], ["...."])
	var b := Policy.new_body(Vector2(0.98, 0.5))
	var hc: int = t.height_calls
	var oc: int = t.obstruction_calls
	var r := Policy.move(b, Vector2(1, 0), 1.0 / 60.0, 0, 1.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_LEDGE, "refused by the injected height")
	check(t.height_calls > hc and t.obstruction_calls > oc, "both callables were asked")
	t.set_level(Vector2i(1, 0), 0)
	r = Policy.move(b, Vector2(1, 0), 1.0 / 60.0, 0, 1.0, t.height_at, t.obstruction_at)
	check(r.x == Policy.S_OK, "a changed answer is used at once (no cache)")
	var flat := func(_p: Vector2) -> int: return 0
	var wall := func(p: Vector2) -> String: return Policy.O_SOLID if p.x > 2.0 else Policy.O_FREE
	var w := Policy.new_body(Vector2(1.95, 0.5))
	r = Policy.move(w, Vector2(1, 0), 1.0, 0, 1.0, flat, wall)
	check(r.x == Policy.S_BLOCKED and near(w.pos.x, 1.95), "any callable works, no grid needed")
	var custom := func(_p: Vector2) -> String: return "lava"
	check(Policy.is_blocked(Policy.new_body(Vector2.ZERO), Vector2.ONE, custom), "an unknown obstruction answer blocks on foot")
	return true


func test_prompts_et_en() -> bool:
	check(Policy.prompt("et", "", false) == "A / E · Hüppa", "ET jump prompt")
	check(Policy.prompt("en", "", false) == "A / E · Jump", "EN jump prompt")
	check(Policy.prompt("et", "", true) == "Kõrgusaste · A / E või F · Hüppa üles", "ET ledge prompt")
	check(Policy.prompt("en", "", true) == "Ledge · A / E or F · Jump up", "EN ledge prompt")
	check(Policy.prompt("et", "Raiu puud", true) == "A / E · Raiu puud", "a target wins over the ledge hint")
	var c = ctl_on("targets")
	c.body.pos = Vector2(5.5, 3.5)
	check(c.prompt() == "A / E · Raiu puud", "ET tree prompt")
	c.toggle_language()
	check(c.prompt() == "A / E · Chop tree", "EN tree prompt")
	c.body.pos = Vector2(6.95, 6.5)
	for i in 3:
		c.frame(1.0 / 60.0, Vector2(1, 0))
	check(c.prompt() == "Ledge · A / E or F · Jump up", "EN ledge prompt after a refusal")
	for i in 71:
		c.frame(1.0 / 60.0, Vector2.ZERO)
	check(c.prompt() == "Ledge · A / E or F · Jump up", "still the ledge prompt at 1.18 s")
	for i in 2:
		c.frame(1.0 / 60.0, Vector2.ZERO)
	check(c.prompt() == "A / E · Jump", "back to the jump prompt after 1.2 s")
	return true


func test_fixture_consistency() -> bool:
	check(same(Scenarios.ORDER, Scenarios.SPEC.keys()), "ORDER matches SPEC")
	for id in Scenarios.ORDER:
		var s: Dictionary = Scenarios.SPEC[id]
		check(s.levels.size() == 12 and s.marks.size() == 12, id + ": 12 rows")
		for y in 12:
			check(String(s.levels[y]).length() == 12 and String(s.marks[y]).length() == 12, id + ": 12 columns")
		var t = Scenarios.terrain(id)
		for y in 12:
			for x in 12:
				var m: String = t.mark_of(Vector2i(x, y))
				check(".wst#b".contains(m), "%s: known mark %s" % [id, m])
				if m == "w" or m == "s":
					check(t.level_of(Vector2i(x, y)) == 0, "%s: water is level 0 as in 0.6" % id)
		var b: Dictionary = Scenarios.body(id)
		var o: String = t.obstruction_at(b.pos)
		check(o == (Policy.O_SEA if b.in_boat else Policy.O_FREE), id + ": start is open")
		for lang in ["et", "en"]:
			check(String(Scenarios.TITLE[lang].get(id, "")) != "", "%s: %s title" % [id, lang])
	return true


func test_strings_et_en() -> bool:
	var DemoScript = load("res://demo/step_demo.gd")
	for table in [Policy.TEXT, Scenarios.TITLE, Scenarios.LABEL, Progress.NAME, DemoScript.TEXT, DemoScript.HELP]:
		check(table.has("et") and table.has("en"), "both languages")
		if table["et"] is Dictionary:
			check(same(table["et"].keys(), table["en"].keys()), "same keys in both languages")
			for k in table["et"]:
				check(str(table["et"][k]) != "" and str(table["en"][k]) != "", "no empty string for " + str(k))
	return true


# ------------------------------------------------------------------ scene

func key(code: Key, pressed := true, echo := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = pressed
	e.echo = echo
	return e


func pad(button: JoyButton, pressed := true) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = button
	e.pressed = pressed
	return e


func axis(a: JoyAxis, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = a
	e.axis_value = value
	return e


func new_scene() -> Node:
	var s = DemoScene.instantiate()
	s.auto_frames = false
	root.add_child(s)
	return s


func drop_scene(s: Node) -> void:
	root.remove_child(s)
	s.free()


func frames(s, n: int, dt := 1.0 / 60.0) -> void:
	for i in n:
		s.step(dt)


func test_scene_fresh_press_versus_hold() -> bool:
	var s = new_scene()
	check(s.handle_event(key(KEY_E)), "E used")
	check(s.ctl.body.jumps == 1, "E jumps")
	for i in 120:
		if i % 4 == 0:
			s.handle_event(key(KEY_E, true, true))
		if i % 30 == 0:
			s.handle_event(key(KEY_E, true, false))
		s.step(1.0 / 60.0)
	check(s.ctl.body.jumps == 1, "held E with key repeat: still one jump")
	s.handle_event(key(KEY_E, false))
	s.handle_event(key(KEY_E))
	check(s.ctl.body.jumps == 2, "release and press: second jump")
	frames(s, 60)
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.body.jumps == 3, "pad A while E is held: separate button, new jump as in 0.6")
	for i in 120:
		if i % 10 == 0:
			s.handle_event(pad(JOY_BUTTON_A))
		s.step(1.0 / 60.0)
	check(s.ctl.body.jumps == 3, "held A: one jump")
	s.handle_event(pad(JOY_BUTTON_A, false))
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.body.jumps == 4, "fresh A: new jump")
	frames(s, 60)
	s.handle_event(key(KEY_F))
	frames(s, 60)
	s.handle_event(key(KEY_F, true, true))
	s.handle_event(key(KEY_F))
	check(s.ctl.body.jumps == 5, "held F: one jump")
	drop_scene(s)
	return true


func test_scene_keyboard_path() -> bool:
	var s = new_scene()
	check(s.ctl.scenario == "ledges", "first map")
	for pair in [[KEY_D, Vector2(1, 0)], [KEY_RIGHT, Vector2(1, 0)], [KEY_A, Vector2(-1, 0)], [KEY_LEFT, Vector2(-1, 0)], [KEY_W, Vector2(0, -1)], [KEY_UP, Vector2(0, -1)], [KEY_S, Vector2(0, 1)], [KEY_DOWN, Vector2(0, 1)]]:
		s.ctl.reset_position()
		var start: Vector2 = s.ctl.body.pos
		s.handle_event(key(pair[0]))
		frames(s, 6)
		s.handle_event(key(pair[0], false))
		var moved: Vector2 = s.ctl.body.pos - start
		check(moved.normalized().distance_to(pair[1]) < 0.001, "key %s moves %s" % [OS.get_keycode_string(pair[0]), pair[1]])
		var stop: Vector2 = s.ctl.body.pos
		frames(s, 3)
		check(s.ctl.body.pos == stop, "release stops")
	s.handle_event(key(KEY_D))
	s.handle_event(key(KEY_RIGHT))
	s.handle_event(key(KEY_RIGHT, false))
	check(s.is_down("move_right"), "D still held after Right is released")
	s.handle_event(key(KEY_D, false))
	check(not s.is_down("move_right"), "both released")
	s.ctl.reset_position()
	s.handle_event(key(KEY_F))
	check(s.ctl.body.jumps == 1, "F jumps")
	s.handle_event(key(KEY_V))
	check(s.ctl.body.camera == 1, "V turns the view")
	s.handle_event(key(KEY_Z))
	check(s.ctl.body.camera == 0, "Z turns back")
	frames(s, 60)
	s.handle_event(key(KEY_SPACE))
	check(near(s.ctl.cooldown, 0.35), "Space swings")
	var pts: int = s.ctl.progress.points
	s.handle_event(key(KEY_K))
	check(s.ctl.progress.points == pts - 1 and Progress.rank(s.ctl.progress, "gather") == 1, "K spends a point on Gathering")
	s.handle_event(key(KEY_P))
	check(s.ctl.paused, "P pauses")
	s.handle_event(key(KEY_P, false))
	s.handle_event(key(KEY_ESCAPE))
	check(not s.ctl.paused, "Esc unpauses")
	s.handle_event(key(KEY_L))
	check(s.ctl.lang == "en" and s._prompt.text == "A / E · Jump", "L switches to English")
	s.ctl.body.pos = Vector2(3.5, 6.5)
	s.handle_event(key(KEY_BACKSPACE))
	check(s.ctl.body.pos == Scenarios.SPEC.ledges.start, "Backspace back to the start")
	s.handle_event(key(KEY_PAGEDOWN))
	check(s.ctl.scenario == "second_rise", "PgDn next map")
	s.handle_event(key(KEY_TAB))
	check(s.ctl.scenario == "walk_down", "Tab next map")
	s.handle_event(key(KEY_PAGEUP))
	check(s.ctl.scenario == "second_rise", "PgUp previous map")
	s.handle_event(key(KEY_6))
	check(s.ctl.scenario == "boat", "6 selects the boat")
	check(s.ctl.progress.points == pts - 1, "maps keep the spent points")
	s.handle_event(key(KEY_E))
	check(s.ctl.last_press == Policy.P_TARGET and s._prompt.text == "A / E · Go ashore", "E in the boat goes for the shore")
	drop_scene(s)
	return true


func test_scene_pad_path() -> bool:
	var s = new_scene()
	var start: Vector2 = s.ctl.body.pos
	s.handle_event(axis(JOY_AXIS_LEFT_X, 0.15))
	s.handle_event(axis(JOY_AXIS_LEFT_Y, -0.15))
	frames(s, 10)
	check(s.ctl.body.pos == start, "stick inside the 0.18 deadzone does not move")
	s.handle_event(axis(JOY_AXIS_LEFT_X, 0.9))
	s.handle_event(axis(JOY_AXIS_LEFT_Y, 0.0))
	frames(s, 6)
	check(near(s.ctl.body.pos.x - start.x, 105.0 / 32.0 * 0.9 * 6.0 / 60.0), "stick 0.9 moves at 90 percent")
	s.handle_event(axis(JOY_AXIS_LEFT_X, 0.0))
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.body.jumps == 1, "A jumps with no target")
	s.handle_event(pad(JOY_BUTTON_A, false))
	s.handle_event(pad(JOY_BUTTON_DPAD_RIGHT))
	check(s.ctl.body.camera == 1, "D-pad right turns the view")
	s.handle_event(pad(JOY_BUTTON_DPAD_LEFT))
	check(s.ctl.body.camera == 0, "D-pad left turns back")
	frames(s, 60)
	s.handle_event(pad(JOY_BUTTON_X))
	check(near(s.ctl.cooldown, 0.35), "X swings")
	s.handle_event(pad(JOY_BUTTON_Y))
	check(Progress.rank(s.ctl.progress, "gather") == 1, "Y spends a point")
	s.handle_event(pad(JOY_BUTTON_Y, false))
	s.handle_event(pad(JOY_BUTTON_Y))
	check(Progress.rank(s.ctl.progress, "leap") == 1, "Y again buys Leap")
	s.handle_event(pad(JOY_BUTTON_START))
	check(s.ctl.paused and not s._prompt_box.visible, "Start pauses and hides the prompt")
	s.handle_event(pad(JOY_BUTTON_START, false))
	s.handle_event(pad(JOY_BUTTON_START))
	check(not s.ctl.paused, "Start again unpauses")
	s.handle_event(pad(JOY_BUTTON_BACK))
	check(s.ctl.lang == "en", "Back switches language")
	s.handle_event(pad(JOY_BUTTON_LEFT_SHOULDER))
	check(s.ctl.body.pos == Scenarios.SPEC.ledges.start, "LB back to the start")
	s.handle_event(axis(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	check(s.ctl.scenario == "second_rise", "RT next map")
	s.handle_event(axis(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	check(s.ctl.scenario == "second_rise", "held RT does not repeat")
	s.handle_event(axis(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	s.handle_event(axis(JOY_AXIS_TRIGGER_LEFT, 1.0))
	check(s.ctl.scenario == "ledges", "LT previous map")
	s.handle_event(axis(JOY_AXIS_TRIGGER_LEFT, 0.0))
	# Pad A with a same-level target: the target wins, there is no pad jump.
	s.load_scenario("targets")
	s.ctl.body.pos = Vector2(5.5, 3.5)
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.last_press == Policy.P_TARGET and s.ctl.body.jumps == 0, "pad A uses the tree; 0.6 has no other pad jump")
	drop_scene(s)
	return true
