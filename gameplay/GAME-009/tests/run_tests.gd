extends SceneTree
## GAME-009 headless tests of the rules. From gameplay/GAME-009 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise. A test that stops on a script error returns null and counts as failed.

const P := preload("res://fixtures/players.gd")
const Rules := preload("res://boss_rules.gd")
const Boss := preload("res://boss_world.gd")
const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Terrain := preload("res://fixtures/real_terrain.gd")

const TESTS := [
	"test_borrowed_modules_unchanged",
	"test_data_is_complete",
	"test_off_by_default_changes_nothing",
	"test_on_changes_nothing_elsewhere",
	"test_damaged_saves",
	"test_every_mark_can_be_left_in_time",
	"test_marks_hold_still_and_come_first",
	"test_nothing_else_hurts",
	"test_touching_does_not_hurt",
	"test_reach_from_the_body",
	"test_knocks_count",
	"test_bow_and_tools",
	"test_stage_is_kept",
	"test_running_out_of_hearts",
	"test_warnings_get_longer",
	"test_walking_out_ends_it",
	"test_pause_stops_everything",
	"test_the_win_and_one_gift",
	"test_full_bag_waits",
	"test_reload_at_every_step",
	"test_friend_stays",
	"test_calm_switch",
	"test_switching_off_again",
	"test_the_route_by_pad",
	"test_the_route_by_keyboard",
	"test_players_of_three_kinds",
	"test_a_second_boss",
	"test_fan_and_row",
	"test_a_row_strikes_one_after_another",
	"test_mistakes_in_the_data_are_named",
	"test_the_world_goes_on",
	"test_the_present_by_controller_and_by_key",
	"test_another_save_during_the_rest",
	"test_bats_are_neither_lost_nor_doubled",
	"test_two_bosses_in_one_cave",
	"test_a_boss_outside",
	"test_the_clearing_at_night",
	"test_running_out_of_the_door_still_wins",
	"test_simm_stands_before_the_resting_face",
	"test_the_king_by_pad",
	"test_the_tree_by_pad",
	"test_the_king_comes_after_the_crystal",
	"test_a_save_in_the_middle",
	"test_hunger_waits_in_the_hall",
	"test_the_pool_does_not_burn",
	"test_a_thing_beside_the_friend",
	"test_no_bats_on_the_way",
	"test_same_seed_same_fight",
	"test_a_chest_in_the_door",
	"test_a_chest_beside_the_resting_tree",
	"test_no_arrows_from_outside",
	"test_fast_tapping_with_the_bow",
	"test_out_of_a_house_in_the_clearing",
	"test_a_key_held_through_the_dark",
]

var failures: Array = []
var checks := 0
var current := ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var t0 := Time.get_ticks_msec()
	var only := ""
	for a in OS.get_cmdline_user_args():
		only = a
	var ran := 0
	for t in TESTS:
		if only != "" and not t.contains(only):
			continue
		current = t
		ran += 1
		var before := failures.size()
		var done = call(t)
		if done != true:
			failures.append(t + ": did not finish")
		print("%s %s" % ["PASS" if failures.size() == before else "FAIL", t])
	for f in failures:
		print("  FAILED ", f)
	print("%d tests, %d checks, %d failures, %.1f s" % [ran, checks, failures.size(), (Time.get_ticks_msec() - t0) / 1000.0])
	quit(0 if failures.is_empty() and ran > 0 else 1)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok and not failures.has(current + ": " + what):
		failures.append(current + ": " + what)


# ------------------------------------------------------------------------------------------------ help

func lava() -> Dictionary:
	return P.defs().lavatron


func second() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/second_boss.json")).bosses.pebble


func awake(x := 56.5, y := 15.4) -> P:
	var pl := P.new(P.at_door())
	pl.w.state.player.x = x * 32
	pl.w.state.player.y = y * 32
	pl.w.boss.mode = "pause"
	pl.w.boss.d = 0.05
	return pl


func types(ev: Array) -> Array:
	return ev.map(func(e): return e.type)


func run(pl: P, seconds: float, way := Vector2.ZERO) -> Array:
	var ev := []
	for i in int(seconds * 60.0):
		ev.append_array(pl.frame([], way))
	return ev


func until(pl: P, type: String, seconds := 20.0) -> bool:
	for i in int(seconds * 60.0):
		if type in types(pl.frame()):
			return true
	return false


func beaten(pl: P) -> void:
	pl.w.boss.hp = 1.0
	pl.w.boss.since = 9.0
	Boss._answer(pl.w, pl.w.boss_id, pl.w.boss_defs[pl.w.boss_id], pl.w.boss, Rules.knock(pl.w.boss, pl.w.boss_defs[pl.w.boss_id], 1)[-1], [])


func bag(w: Dictionary) -> Dictionary:
	var out := {}
	for k in w.state.inventory:
		if w.state.inventory[k] > 0:
			out[k] = int(w.state.inventory[k])
	return out


## A reload as 0.6 does it, then the encounter is switched on again.
func reload(w: Dictionary, defs := {}) -> void:
	Combat.reload_page(w)
	Boss.enable(w, P.defs() if defs.is_empty() else defs, true)


# ------------------------------------------------------------------------------------------------ the pieces

func test_borrowed_modules_unchanged() -> bool:
	var want: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/borrowed.json"))
	for f in want.files:
		check(FileAccess.get_sha256("res://" + f) == want.files[f], f + " differs from the recorded copy of GAME-006")
		var there := ProjectSettings.globalize_path("res://").path_join("../GAME-006").path_join(f)
		if FileAccess.file_exists(there):
			check(FileAccess.get_sha256(there) == want.files[f], f + " differs from gameplay/GAME-006")
	check(want.files.size() == 5, "five borrowed files")
	return true


func test_data_is_complete() -> bool:
	var defs := P.defs()
	check(defs.has("lavatron"), "Lavatron is in the data")
	var t := Terrain.new()
	var w := P.at_door()
	for id in defs:
		var d: Dictionary = defs[id]
		var room := Rules.hall(d)
		check(Rules.check(d).is_empty(), id + ": %s" % [Rules.check(d)])
		check(room.has_point(Rules.place(d.home)), id + ": home in the hall")
		check(not room.has_point(Rules.place(d.door)), id + ": the door is outside the hall")
		for c in [[d.leash[0], d.leash[1]], [d.leash[2], d.leash[3]]]:
			check(room.grow(-float(d.body) - 60.0).has_point(Rules.place(c)), id + ": Simm fits between the boss and every wall")
		var door := Rules.place(d.door)
		check(not t.blocked(w, door.x, door.y, false, d.where != "outside"), id + ": the door is free")
		check(d.stages[0].from == 1.0, id + ": the first stage starts full")
		for i in range(1, d.stages.size()):
			check(d.stages[i].from < d.stages[i - 1].from and d.stages[i].from > 0, id + ": stages go down")
		for s in d.stages:
			for e in s.pattern:
				for n in ([e.near, e.far] if e is Dictionary else [e]):
					check(d.attacks.has(n), id + ": attack " + str(n))
		for n in d.attacks:
			var a: Dictionary = d.attacks[n]
			check(a.shape in ["ringSimm", "ringSelf", "strip", "fan", "row", "drops"], id + ": shape of " + n)
			check(a.warn >= 1.5 and a.strike <= 0.4 and a.hearts == 1, id + ": " + n + " warns long, strikes short, costs one heart")
			if a.shape == "drops":
				check(a.near > 2 * a.r + a.gap and a.gap >= 2 * d.drawnLarger + 8, id + ": room between the drops, also as drawn")
		for item in d.gift.items:
			check(w.state.inventory.has(item), id + ": gift " + item + " is an item of the game")
	return true


# ------------------------------------------------------------------------------------------------ off means off

func _wander(w: Dictionary, frames: int, seed_: int, use_boss: bool) -> Array:
	var r := RandomNumberGenerator.new()
	r.seed = seed_
	var out := []
	var way := Vector2.ZERO
	for i in frames:
		if i % 45 == 0:
			way = Vector2.from_angle(r.randf() * TAU)
		var b := [2] if r.randf() < 0.02 else []
		var pad := {"buttons": b, "axes": [way.x, way.y, 0.0, 0.0]}
		if use_boss:
			Boss.frame(w, P.DT, pad, i * 16.0)
		else:
			Region.frame(w, P.DT, pad, i * 16.0)
		if i % 60 == 0:
			out.append([w.state.player.x, w.state.player.y, w.state.health, w.state.hunger, w.bats.size(), w.seed])
	out.append(JSON.stringify(w.state, "", true, true))
	return out


func test_off_by_default_changes_nothing() -> bool:
	for s in 3:
		var a := P.at_door(["hand", "axe", "pickaxe", "torch"], false)
		var b := P.at_door(["hand", "axe", "pickaxe", "torch"], false)
		check(_wander(a, 1800, s + 1, false) == _wander(b, 1800, s + 1, true), "the last hall without the switch, seed %d" % s)
		check(not b.state.has("bosses"), "nothing new in the save")
	return true


func test_on_changes_nothing_elsewhere() -> bool:
	var a := P.world(["hand", "axe"], false)
	var b := P.world(["hand", "axe"], true)
	check(_wander(a, 1800, 5, false) == _wander(b, 1800, 5, true), "outside, switched on")
	Region.enter_cave(a, "volcano")
	check(not a.state.inCave, "0.6 asks for pickaxe and torch")
	a = P.world(["hand", "axe", "pickaxe", "torch"], false)
	b = P.world(["hand", "axe", "pickaxe", "torch"], true)
	for w in [a, b]:
		Region.enter_cave(w, "cave")
	check(_wander(a, 1800, 6, false) == _wander(b, 1800, 6, true), "in the forest cave, switched on")
	check(b.boss_id == "", "no boss there")
	return true


func test_damaged_saves() -> bool:
	for bad in [null, 5, "x", [], {}, {"won": "yes", "gift": 3, "tries": "many", "stage": null}, {"tries": NAN, "stage": INF, "at": [1]}, {"stage": 99, "tries": -4}, {"left": -3}, {"left": "x"}]:
		var r := Rules.record(bad)
		check(r.keys() == ["won", "gift", "tries", "stage", "left", "day", "at"] and not r.won and r.gift == "none" and r.tries >= 0, "a fresh record from " + str(bad))
		var f := Rules.open(lava(), r)
		check(f.mode == "sleep" and f.hp > 0.0, "the fight opens from " + str(bad))
	check(Rules.record({"won": true, "gift": "none"}).gift == "waiting", "won without a gift: it still waits")
	check(Rules.record({"won": true, "gift": "taken"}).gift == "taken", "taken stays taken")
	check(Rules.record({"won": false, "gift": "taken"}).gift == "none", "no gift without a win")
	var w := P.at_door([ "hand", "axe", "pickaxe", "torch"], false)
	w.state.bosses = "broken"
	Boss.enable(w, P.defs(), true)
	check(w.boss.mode == "sleep", "a broken list of bosses")
	for at in [[0, 0], [99999, 5], [-3, 400], [1600, 100], [1e300, 1], [1808, 700], []]:      # a friend whose place is damaged or lies in a hall that was moved
		var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], false))
		pl.w.state.bosses = {"lavatron": {"won": true, "gift": "waiting", "at": at}}
		Boss.enable(pl.w, P.defs())
		pl.walk_to(Rules.gift_at(lava(), pl.w.boss), 20.0, 8.0)
		check(types(pl.press(0)) == ["gift"], "the present can be reached from %s" % [at])
	return true


# ------------------------------------------------------------------------------------------------ fair warnings

## The time that is left to think: for every attack, for Lavatron at the middle and at the four ends of its walk, for every place of
## the hall where Simm can stand, the warning minus the shortest walk (around walls and Lavatron) out of the painted marks.
func test_every_mark_can_be_left_in_time() -> bool:
	_time_left("lavatron", lava())
	_time_left("king", P.defs().king)
	_time_left("tree", P.defs().tree)
	_time_left("pebble", second())
	return true


## For every place of the hall and every attack: the warning minus the walk out of the marks as they are drawn, at 105 px/s.
func _time_left(id: String, d: Dictionary) -> void:
	var t := Terrain.new()
	var w := P.at_door()
	w.state.caveKind = d.where
	var room := Rules.hall(d)
	var grown := float(d.drawnLarger)
	var worst := {}
	const STEP := 12.0
	for at in [d.home, [d.leash[0], d.leash[1]], [d.leash[2], d.leash[1]], [d.leash[0], d.leash[3]], [d.leash[2], d.leash[3]]]:
		var boss := Rules.place(at)
		var free := {}
		for i in range(-1, int(room.size.x / STEP) + 1):
			for j in range(0, int(room.size.y / STEP) + 6):
				var q := room.position + Vector2(i + 0.5, j + 0.5) * STEP
				var ok: bool = not t.blocked(w, q.x, q.y, false, d.where != "outside") and q.distance_to(boss) >= d.body
				for r in d.rims:
					ok = ok and q.distance_to(Vector2(r[0], r[1]) * 32.0) >= r[2]
				if ok:
					free[Vector2i(i, j)] = q
		check(free.size() > 700, "%s: the hall is measured (%d places)" % [id, free.size()])
		for name in d.attacks:
			for cell in free:
				if (cell.x + cell.y) % 3 or not room.has_point(free[cell]):
					continue
				var f := Rules.open(d, Rules.record(null), cell.x * 100 + cell.y)
				f.x = boss.x
				f.y = boss.y
				var one := d.duplicate()
				one.stages = [{"from": 1.0, "pattern": [name]}]
				Rules._warn(f, one, {"x": free[cell].x, "y": free[cell].y})
				if not Rules.hit_by(f, free[cell].x, free[cell].y):
					continue
				var shapes := []
				for s in f.shapes:
					var g: Dictionary = s.duplicate()
					if g.has("r"): g.r += grown
					else: g.w += 2.0 * grown
					shapes.append(g)
				var left: float = f.d - _way_out(free, shapes, cell) * STEP / 105.0
				if left < worst.get(name, INF):
					worst[name] = left
	for name in d.attacks:
		check(worst.has(name) and worst[name] >= 0.8, "%s: %s leaves %.2f s to think" % [id, name, worst.get(name, -1.0)])
	print("    %s, seconds to think in the worst place: " % id, ", ".join(worst.keys().map(func(k): return "%s %.2f" % [k, worst[k]])))


func _way_out(free: Dictionary, shapes: Array, from: Vector2i) -> float:
	var dist := {from: 0.0}
	var open := [from]
	while not open.is_empty():
		var best := 0
		for i in open.size():
			if dist[open[i]] < dist[open[best]]:
				best = i
		var c: Vector2i = open.pop_at(best)
		var hit := false
		for s in shapes:
			hit = hit or Rules.inside(s, free[c].x, free[c].y)
		if not hit:
			return dist[c]
		for n in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
			var q: Vector2i = c + n
			if not free.has(q):
				continue
			var l: float = dist[c] + (1.0 if n.x == 0 or n.y == 0 else 1.4142)
			if l < dist.get(q, INF):
				if not dist.has(q):
					open.append(q)
				dist[q] = l
	return INF


func test_marks_hold_still_and_come_first() -> bool:
	for s in 6:
		var pl := awake()
		pl.w.boss.stage = s % 2
		pl.w.boss.seed = s + 11
		var d := lava()
		var r := RandomNumberGenerator.new()
		r.seed = s
		var was := ""
		var warned := 0.0
		var name := ""
		var way := Vector2.ZERO
		var at := Vector2.ZERO
		var strikes := 0
		for i in 3600:
			if i % 40 == 0:
				way = Vector2.from_angle(r.randf() * TAU)
			pl.w.invulnerable = 0.5
			if not Rules.in_hall(d, pl.pos().x, pl.pos().y):
				way = (Vector2(pl.w.boss.x, pl.w.boss.y) - pl.pos()).normalized()
			var ev := pl.frame([], way)
			var f: Dictionary = pl.w.boss
			for e in ev:
				if e.type == "warn":
					check(name == "", "one attack at a time")
					name = e.attack
					warned = 0.0
					was = str(f.shapes)
					at = Vector2(f.x, f.y)
				if e.type == "strike":
					strikes += 1
					check(e.attack == name and warned >= float(d.attacks[name].warn) - 0.02, "%s struck after %.2f s" % [name, warned])
					name = ""
				if e.type in ["calm", "wake"]:
					name = ""
			if name != "":
				warned += P.DT
				check(str(f.shapes) == was and at == Vector2(f.x, f.y), "marks and Lavatron hold still during a warning")
				var n: int = Rules.marks(f).shapes.size()
				check(n >= 3 and n <= 4 if name == "drops" else n == 1, "%d marks of %s" % [n, name])
			elif not f.mode in ["strike", "warn"]:
				check(Rules.marks(f).shapes.is_empty(), "no marks without an attack")
		check(strikes >= 5, "strikes were seen (%d)" % strikes)
	return true


## Hearts are lost only to a strike, only inside a mark, only in the hall, one at a time.
func test_nothing_else_hurts() -> bool:
	var lost := 0
	for s in 8:
		var pl := awake()
		pl.w.boss.stage = s % 2
		var r := RandomNumberGenerator.new()
		r.seed = 100 + s
		var way := Vector2.ZERO
		for i in 3000:
			if i % 30 == 0:
				way = (Vector2(pl.w.boss.x, pl.w.boss.y) - pl.pos()).normalized() if r.randf() < 0.5 else Vector2.from_angle(r.randf() * TAU)
			var hearts: int = pl.w.state.health
			var ev := pl.frame([2] if r.randf() < 0.05 else [], way)
			var t := types(ev)
			if pl.w.state.health < hearts:
				lost += 1
				check(t.has("hurt") and pl.w.state.health == hearts - 1, "a heart went without a strike at %s" % pl.pos())
				check(Rules.in_hall(lava(), pl.pos().x, pl.pos().y), "hurt outside the hall")
			if t.has("hurt"):
				# Lavatron's body may have moved Simm by one step after the hit
				var near := [Vector2.ZERO, Vector2(2, 0), Vector2(-2, 0), Vector2(0, 2), Vector2(0, -2)]
				check(pl.w.boss.shapes.is_empty() or near.any(func(o): return Rules.hit_by(pl.w.boss, pl.pos().x + o.x, pl.pos().y + o.y)), "hurt inside a mark")
			pl.w.state.health = 5
	check(lost > 5, "the test saw Simm being hit (%d)" % lost)
	return true


func test_touching_does_not_hurt() -> bool:
	var pl := awake()
	for i in 2400:
		pl.w.boss.mode = "tired"
		pl.w.boss.t = 0.0
		var p := pl.pos()
		pl.frame([], (Vector2(pl.w.boss.x, pl.w.boss.y) - p).normalized().rotated(0.4 if i > 600 else 0.0))
		check(pl.pos().distance_to(Vector2(pl.w.boss.x, pl.w.boss.y)) > lava().body - 0.01, "Simm stays outside the body")
	check(pl.w.state.health == 5, "no heart lost by leaning on Lavatron")
	pl.w.state.player.x = 51 * 32.0
	pl.w.state.player.y = 10.2 * 32.0
	for i in 600:
		pl.w.boss.mode = "tired"
		pl.w.boss.t = 0.0
		pl.frame([], Vector2(0, -1))
	check(pl.w.state.health == 5, "the pool in the hall has a rim, walking against it does not burn")
	return true


# ------------------------------------------------------------------------------------------------ hitting back

func test_knocks_count() -> bool:
	var pl := awake(56.5, 14.4)
	var full: float = pl.w.boss.hp
	pl.w.boss.d = 9.0
	pl.frame([2])
	check(pl.w.boss.hp == full - 1.0, "a swing takes 1 (%s)" % pl.w.boss.hp)
	pl.frame([2])
	check(pl.w.boss.hp == full - 1.0, "holding the button is not a second swing")
	run(pl, 0.4)
	pl.w.boss.mode = "tired"
	pl.w.boss.d = 9.0
	pl.frame([2])
	check(pl.w.boss.hp == full - 3.0, "a tired Lavatron takes 2")
	pl.w.state.skills.combat = 20
	run(pl, 0.4)
	pl.frame([2])
	check(pl.w.boss.hp == full - 9.0, "a very strong Simm takes at most 3 times 2")
	for m in ["sleep", "wake", "turn", "cool", "won"]:
		var f := Rules.open(lava(), Rules.record(null))
		f.mode = m
		Rules.knock(f, lava(), 3)
		check(f.hp == 60.0, "no damage during " + m)
	pl.w.state.player.x += 200
	run(pl, 0.4)
	var hp: float = pl.w.boss.hp
	pl.frame([2])
	check(pl.w.boss.hp == hp, "out of reach is out of reach")
	return true


func test_reach_from_the_body() -> bool:
	for d in [36.0, 45.0, 55.0, 65.0, 71.0, 74.0, 90.0]:
		for turn in 8:
			for by_key in [false, true]:
				var pl := awake()
				pl.w.boss.mode = "tired"
				pl.w.boss.d = 9.0
				var way := Vector2.RIGHT.rotated(turn * PI / 4)
				pl.w.state.player.x = pl.w.boss.x + way.x * d
				pl.w.state.player.y = pl.w.boss.y + way.y * d
				pl.frame([])
				pl.w.aim = {"x": way.x, "y": way.y}                       # looking away from Lavatron
				if by_key: Combat.key_down(pl.w, "Space")
				pl.frame([] if by_key else [2])
				run(pl, 0.1)
				check((pl.w.boss.hp < 60.0) == (d < 72.0), "a swing from %d away, direction %d, key %s" % [d, turn, by_key])
				check(pl.w.state.health == 5, "standing near does not hurt (%d, %d, %s)" % [d, turn, by_key])
	return true


func test_bow_and_tools() -> bool:
	for tool in 5:
		var pl := awake(56.5, 14.4)
		pl.w.state.tools = Combat.TOOLS.duplicate()
		pl.w.tool = tool
		pl.w.aim = {"x": 0.0, "y": -1.0}
		pl.w.boss.d = 9.0
		pl.frame([2])
		run(pl, 0.5)
		check(pl.w.boss.hp < 60.0, "%s reaches Lavatron" % Combat.TOOLS[tool])
	for x in [-40.0, -30.0, 0.0, 30.0, 40.0]:                 # past the middle, straight up
		var side := awake(56.5, 17.0)
		side.w.state.player.x += x
		side.w.state.tools = Combat.TOOLS.duplicate()
		side.w.tool = 3
		side.w.aim = {"x": 0.0, "y": -1.0}
		side.w.boss.d = 9.0
		Combat.key_down(side.w, "Space")
		run(side, 1.3)
		side.w.aim = {"x": 0.0, "y": -1.0}
		Combat.key_up(side.w, "Space")
		run(side, 0.8)
		check(side.w.boss.hp < 60.0, "an arrow %d beside the middle lands on the body" % x)
	var far := awake(56.5, 16.8)
	far.w.state.tools = Combat.TOOLS.duplicate()
	far.w.tool = 3
	far.w.aim = {"x": 0.0, "y": -1.0}
	far.w.boss.d = 9.0
	Combat.key_down(far.w, "Space")
	run(far, 1.3)
	Combat.key_up(far.w, "Space")
	run(far, 0.6)
	check(far.w.boss.hp == 57.0, "a full draw takes the most, 3 (%s)" % far.w.boss.hp)
	check(far.w.arrows.is_empty(), "the arrow is spent")
	return true


# ------------------------------------------------------------------------------------------------ fair retry

func test_stage_is_kept() -> bool:
	var pl := awake(56.5, 14.4)
	pl.w.boss.hp = 31.0
	pl.w.boss.d = 9.0
	var ev := pl.frame([2])
	check(types(ev) == ["knock", "stage"] and pl.w.boss.stage == 1 and pl.w.boss.mode == "turn", "half: %s" % [types(ev)])
	check(Rules.marks(pl.w.boss).shapes.is_empty(), "the turn is calm")
	check(JSON.parse_string(pl.w.stored).state.bosses.lavatron.stage == 1, "the half is in the save")
	pl.w.boss.hp = 10.0
	reload(pl.w)
	check(pl.w.boss.hp == 30.0 and pl.w.boss.stage == 1 and pl.w.boss.mode == "sleep", "after a reload it goes on from the half")
	return true


func test_running_out_of_hearts() -> bool:
	var pl := awake()
	var w := pl.w
	w.state.inventory.wood = 7
	w.state.inventory.star = 1
	w.state.day = 4
	w.state.xp = 12
	var bag_was := bag(w)
	var drops: int = w.state.drops.size()
	w.state.health = 1
	check(until(pl, "fall"), "the last heart")
	check(w.death == null and w.state.health == 5, "0.6's way back to the camp does not start")
	var seen := false
	for i in 240:
		var t := types(pl.frame([2, 0], Vector2(1, 0)))
		if t.has("again"):
			seen = true
			break
	check(seen, "Simm gets up again")
	var door := Rules.place(lava().door)
	check(pl.pos().distance_to(door) < 1.0, "at the door of the hall")
	check(w.state.health == 5 and w.state.day == 4 and w.state.inCave, "all hearts, same day, still in the volcano")
	check(bag(w) == bag_was and w.state.xp == 12 and w.state.drops.size() == drops, "nothing lost")
	check(w.boss.mode == "sleep" and w.boss.hp == 60.0, "Lavatron sleeps again, untouched as it was")
	check(w.state.bosses.lavatron.tries == 1, "one try noted")
	check(run(pl, 4.0).is_empty(), "nothing happens until Simm walks in again")
	check(pl.walk_to(Rules.place([56.5, 15.0])) and w.boss.mode != "sleep", "walking in wakes it")
	# Away from the hall the rules of 0.6 hold.
	var other := P.new(P.at_door())
	other.w.state.health = 1
	Combat.damage_player(other.w, 1)
	check(other.w.death != null, "a defeat elsewhere in the volcano stays that of 0.6")
	return true


func test_warnings_get_longer() -> bool:
	var d := lava()
	var got := range(6).map(func(n): return snappedf(Rules.patience(d, n), 0.01))
	check(str(got) == "[1.0, 1.2, 1.4, 1.6, 1.6, 1.6]", "patience %s" % [got])
	var pl := awake()
	Boss._keep(pl.w, "lavatron", {"tries": 2})
	Boss.arrive(pl.w)
	pl.w.state.player.y = 15.4 * 32
	var warn := {}
	for i in 600:
		for e in pl.frame():
			if e.type == "warn" and warn.is_empty():
				warn = e
	check(warn.get("attack", "") == "slam" and is_equal_approx(warn.time, 1.6 * 1.4), "the first warning after two lost visits: %s" % warn)
	return true


func test_walking_out_ends_it() -> bool:
	var pl := awake(56.5, 17.2)
	pl.w.boss.stage = 1
	pl.w.boss.hp = 12.0
	check(until(pl, "warn"), "a warning")
	check(pl.walk_to(Rules.place([56.5, 20.5])), "out by the door during a warning")
	var ev := run(pl, 5.0)
	check(types(ev).has("calm") and not types(ev).has("hurt"), "it calms down: %s" % [types(ev)])
	check(pl.w.boss.mode == "sleep" and pl.w.boss.hp == 12.0, "and sleeps, as tired as it was")
	check(pl.w.state.health == 5, "all hearts")
	check(pl.walk_to(Vector2(pl.w.boss.x, pl.w.boss.y + 60)), "back in")
	check(pl.w.boss.mode != "sleep", "awake again")
	return true


func test_pause_stops_everything() -> bool:
	var pl := awake()
	check(until(pl, "warn"), "a warning")
	Combat.open_modal(pl.w, "pause")
	var was := str(pl.w.boss)
	run(pl, 5.0)
	check(str(pl.w.boss) == was and pl.w.state.health == 5, "a menu stops the warning")
	Combat.close_modal(pl.w)
	check(until(pl, "strike", 3.0), "it goes on afterwards")
	return true


# ------------------------------------------------------------------------------------------------ the gift

func test_the_win_and_one_gift() -> bool:
	var pl := awake(56.5, 14.4)
	var w := pl.w
	w.boss.hp = 2.0
	w.boss.stage = 1
	w.boss.mode = "tired"
	w.boss.d = 9.0
	var bats: int = w.bats.size()
	var ev := pl.frame([2])
	check(types(ev) == ["knock", "won"] and w.boss.mode == "cool", "won: %s" % [types(ev)])
	check(w.bats.size() == bats - 1 and w.boss_body == null, "nothing left to hit")
	check(Boss.target(w).is_empty(), "no gift while it cools down")
	check(until(pl, "friend"), "it sits down")
	check(bag(w).is_empty() and Boss.record(w, "lavatron").gift == "waiting", "the gift waits, the bag is untouched")
	check(run(pl, 3.0).is_empty() and w.state.health == 5, "and stays calm")
	var xp: float = w.state.xp
	var at := Rules.gift_at(lava(), w.boss)
	check(pl.walk_to(at, 20.0), "to the gift")
	check(Boss.target(w).get("kind", "") == "gift", "A means the gift")
	check(types(pl.press(0)) == ["gift"], "taken")
	check(bag(w) == {"star": 2, "crystal": 1}, "what the data says: %s" % bag(w))
	check(w.state.level * 1000 + w.state.xp > 1000 + xp, "experience")
	var had := [bag(w), w.state.xp, w.state.level]
	for i in 5:
		pl.press(0)
	check([bag(w), w.state.xp, w.state.level] == had, "pressing again gives nothing more")
	return true


func test_full_bag_waits() -> bool:
	var pl := awake(56.5, 14.4)
	var w := pl.w
	beaten(pl)
	check(until(pl, "friend"), "won")
	pl.walk_to(Rules.gift_at(lava(), w.boss), 20.0)
	for slots in [0, 1]:                                     # no room at all; room for only one of the two kinds
		w.state.bagSlots = 3
		w.state.inventory.wood = (3 - slots) * int(Combat.STACK_SIZE)
		var was := bag(w)
		var xp: float = w.state.xp
		check(types(pl.press(0)) == ["full"], "full with %d free places" % slots)
		check(bag(w) == was and w.state.xp == xp and Boss.record(w, "lavatron").gift == "waiting", "all or nothing with %d free places" % slots)
	reload(w)
	check(Boss.record(w, "lavatron").gift == "waiting" and w.boss.mode == "won", "it waits over a reload")
	w.state.inventory.wood = 0
	w.started = true
	pl.walk_to(Rules.gift_at(lava(), w.boss), 20.0)
	check(types(pl.press(0)) == ["gift"] and bag(w) == {"star": 2, "crystal": 1}, "with room it is taken")
	return true


func test_reload_at_every_step() -> bool:
	var pl := awake(56.5, 14.4)
	var w := pl.w
	Combat.save(w)
	reload(w)
	w.started = true
	check(pl.pos() == Rules.place(lava().door) and w.boss.mode == "sleep", "a page loaded in the hall starts at its door, Lavatron asleep")
	w.state.player.y = 14.4 * 32
	w.boss.mode = "pause"
	w.boss.d = 9.0
	w.boss.stage = 1
	beaten(pl)
	reload(w)                                                # in the middle of the cooling down
	w.started = true
	check(w.boss.mode == "won" and Boss.record(w, "lavatron").gift == "waiting", "won, the gift waits")
	check(bag(w).is_empty(), "nothing given yet")
	check(pl.pos().distance_to(Vector2(w.boss.x, w.boss.y)) < 60.0, "Simm stays where the save has it")
	pl.walk_to(Rules.gift_at(lava(), w.boss), 20.0)
	check(types(pl.press(0)) == ["gift"], "taken")
	for i in 3:
		reload(w)
		w.started = true
		check(bag(w) == {"star": 2, "crystal": 1}, "still in the bag after reload %d" % i)
		check(types(pl.press(0)) != ["gift"] and bag(w) == {"star": 2, "crystal": 1}, "not given twice")
	Region.exit_cave(w)
	pl.frame()
	check(w.boss.is_empty() and w.boss_id == "", "outside there is no boss")
	Region.enter_cave(w, "volcano")
	pl.frame()
	check(w.boss.mode == "won", "back in the volcano it is still a friend")
	return true


func test_friend_stays() -> bool:
	var pl := awake(56.5, 14.4)
	pl.w.boss.x += 40.0
	beaten(pl)
	until(pl, "friend")
	var at := Vector2(pl.w.boss.x, pl.w.boss.y)
	pl.walk_to(Rules.gift_at(lava(), pl.w.boss), 20.0)
	pl.press(0)
	pl.walk_to(at + Vector2(48, 0), 4.0)
	check(Boss.target(pl.w).get("kind", "") == "friend" and types(pl.press(0)) == ["greet"], "A greets the friend")
	for i in 20:
		pl.frame([2])
		run(pl, 0.4)
	check(pl.w.boss.mode == "won" and pl.w.state.health == 5, "swinging at a friend does nothing")
	reload(pl.w)
	check(Vector2(pl.w.boss.x, pl.w.boss.y).distance_to(at) < 0.01, "it sits where it sat")
	return true


# ------------------------------------------------------------------------------------------------ switches

func test_calm_switch() -> bool:
	var pl := awake()
	pl.w.boss_options = {"calm": true}
	var seen := 0
	for i in 3600:
		for e in pl.frame():
			if e.type == "missed":
				seen += 1
			check(e.type != "hurt" and e.type != "fall", "nothing hurts")
	check(seen >= 5 and pl.w.state.health == 5, "standing still for a minute costs nothing (%d strikes)" % seen)
	return true


func test_switching_off_again() -> bool:
	var plain := P.at_door(["hand", "axe", "pickaxe", "torch"], false)
	var w := P.at_door()
	var d := lava()
	var away: int = plain.bats.filter(func(b): return Combat._entity_cave_kind(b) == "volcano" and Boss._quiet(d, b.x, b.y)).size()
	check(away >= 2 and w.bats.size() == plain.bats.size() - away + 1, "%d bats of the way and the hall are elsewhere, one body in their place" % away)
	Boss.enable(w, P.defs(), false)
	check(w.bats.size() == plain.bats.size() and w.bats.all(func(b): return not b.has("boss")), "switched off: the bats are back, the body is gone")
	Boss.enable(w, P.defs(), true)
	Boss.enable(w, P.defs(), true)
	check(w.bats.filter(func(b): return b.has("boss")).size() == 1, "switching on twice makes one Lavatron")
	Region.exit_cave(w)
	Boss.frame(w, P.DT, null, 0.0)
	check(w.bats.size() == plain.bats.size() and w.boss.is_empty(), "leaving puts everything back")
	return true


# ------------------------------------------------------------------------------------------------ whole visits

func test_the_route_by_pad() -> bool:
	var pl := P.new(P.world(), "child", 4)
	check(pl.walk_in(), "from the entrance to the hall")
	var there := pl.now / 1000.0
	var s := pl.fight(300.0)
	check(pl.w.boss.mode == "won", "won")
	check(pl.walk_to(Rules.gift_at(lava(), pl.w.boss), 20.0), "to the gift")
	pl.press(0)
	check(bag(pl.w) == {"star": 2, "crystal": 1}, "the gift")
	print("    entrance to hall %.0f s, fight %.0f s, all %.0f s of play" % [there, s, pl.now / 1000.0])
	for t in [[56.5, 19.4], [56.5, 26.0], [50.5, 28.4], [32.0, 28.6]]:
		pl.walk_to(Rules.place(t))
	pl.press(0)
	check(not pl.w.state.inCave, "and out again")
	return true


func test_the_route_by_keyboard() -> bool:
	var pl := P.new(P.at_door())
	var w := pl.w
	Combat.key_down(w, "KeyW")
	var ev := []
	for i in 260:
		ev.append_array(Boss.frame(w, P.DT, null, i * 16.0))
	Combat.key_up(w, "KeyW")
	check(types(ev).has("wake"), "W walks in")
	check(pl.pos().distance_to(Vector2(w.boss.x, w.boss.y)) < 52.0, "up to Lavatron")
	w.boss.mode = "tired"
	w.boss.t = 0.0
	w.boss.d = 9.0
	Combat.key_down(w, "Space")
	Combat.key_up(w, "Space")
	Boss.frame(w, P.DT, null, 9000.0)
	check(w.boss.hp == 58.0, "the space bar swings")
	beaten(pl)
	for i in 240:
		Boss.frame(w, P.DT, null, 10000.0 + i * 16.0)
	pl.walk_to(Rules.gift_at(lava(), w.boss), 20.0)
	w.log.clear()
	Combat.key_down(w, "KeyE")
	check(w.log.has("interact") and Boss.use(w) == "gift", "E takes the gift")
	return true


## Players made of rules, not children: how long and how many hearts.
func test_players_of_three_kinds() -> bool:
	for kind in P.KINDS:
		var times := []
		var lost := []
		var tries := []
		for i in 8:
			var pl := P.new(P.at_door(), kind, i * 7 + 1)
			pl.w.state.day = i + 1
			Boss.arrive(pl.w)
			times.append(roundi(pl.fight(400.0)))
			check(pl.w.boss.mode == "won", "%s wins, try %d" % [kind, i])
			lost.append(pl.events.filter(func(e): return e.type == "hurt" or e.type == "fall").size())
			tries.append(Boss.record(pl.w, "lavatron").tries)
		times.sort()
		check(times[-1] <= 150, "%s needs at most two and a half minutes (%d s)" % [kind, times[-1]])
		if kind == "quick":
			check(lost.max() == 0, "leaving every mark at once costs no heart")
		print("    %s: seconds %s, hearts lost %s, new starts %s" % [kind, times, lost, tries])
	return true


func test_a_second_boss() -> bool:
	var defs := {"pebble": second()}
	defs.merge(P.defs())
	var w := P.world(["hand", "axe", "pickaxe", "torch"], false)
	Region.enter_cave(w, "cave")
	w.state.player.x = 45.5 * 32
	w.state.player.y = 38.5 * 32
	Boss.enable(w, defs, true)
	check(w.boss_id == "pebble" and w.boss.max == 24.0, "the other cave has the other boss")
	var pl := P.new(w, "child", 2)
	pl.fight(120.0)
	check(w.boss.mode == "won", "the same rules carry a boss with three stages")
	var used := {}
	for e in pl.events:
		if e.type == "warn": used[e.attack] = true
	check(used.size() == 4, "all four attacks were seen: %s" % [used.keys()])
	pl.walk_to(Rules.gift_at(defs.pebble, w.boss), 20.0)
	pl.press(0)
	check(bag(w).get("stone", 0) == 5, "its own gift")
	check(Boss.record(w, "pebble").gift == "taken" and not Boss.record(w, "lavatron").won, "each has its own record")
	return true


func test_fan_and_row() -> bool:
	var d := second()
	var c := Rules.place(d.home)
	var simm := {"x": c.x + 60.0, "y": c.y + 110.0}
	for name in ["fan", "row"]:
		var one := d.duplicate()
		one.stages = [{"from": 1.0, "pattern": [name]}]
		var f := Rules.open(one, Rules.record(null))
		Rules._warn(f, one, simm)
		check(Rules.hit_by(f, simm.x, simm.y) or name == "row", name + " aims at Simm")
		if name == "fan":
			check(f.shapes.size() == 3, "three strips")
			var way := Vector2(simm.x - c.x, simm.y - c.y).rotated(deg_to_rad(18.0))
			check(not Rules.hit_by(f, c.x + way.x, c.y + way.y), "between two strips it is safe")
		else:
			check(f.shapes.size() >= 3, "%d round places" % f.shapes.size())
			for i in range(1, f.shapes.size()):
				var a: Dictionary = f.shapes[i - 1]
				var b: Dictionary = f.shapes[i]
				check(not Rules.hit_by(f, (a.x + b.x) / 2.0, (a.y + b.y) / 2.0), "between two places it is safe")
				check(Rules.hall(one).has_point(Vector2(b.x, b.y)), "inside the hall")
	return true


func test_a_row_strikes_one_after_another() -> bool:
	var d := second()
	d.stages = [{"from": 1.0, "pattern": ["row"]}]
	var c := Rules.place(d.home)
	var simm := {"x": c.x, "y": c.y + 100.0}
	var f := Rules.open(d, Rules.record(null))
	Rules._warn(f, d, simm)
	var shapes: Array = f.shapes.duplicate(true)
	check(shapes.size() >= 2 and shapes[0].after == 0.0 and shapes[1].after > 0.0, "each a little later")
	for k in shapes.size():
		var g := f.duplicate(true)
		var at := {"x": shapes[k].x, "y": shapes[k].y}
		var hurt := -1.0
		var t := 0.0
		while g.mode in ["warn", "strike"]:
			for e in Rules.tick(g, d, P.DT, at):
				if e.type == "strike": t = 0.0
				if e.type == "hurt":
					check(hurt < 0.0, "one heart for the whole row")
					hurt = t
			t += P.DT
		check(absf(hurt - shapes[k].after) < 0.05, "place %d strikes at %.2f s (%.2f)" % [k, shapes[k].after, hurt])
	return true


func test_mistakes_in_the_data_are_named() -> bool:
	var good := second()
	check(Rules.check(good).is_empty(), "the test stone is fine")
	for how in [func(d): d.where = "moon", func(d): d.erase("gift"), func(d): d.attacks.rain.shape = "wave", func(d): d.attacks.rain.erase("gap"),
			func(d): d.stages[1].pattern = ["storm"], func(d): d.stages[1].from = 1.5, func(d): d.stages = [], func(d): d.home = [0, 0], func(d): d.door = d.home]:
		var d := good.duplicate(true)
		how.call(d)
		check(Rules.check(d).size() == 1, "one mistake named: %s" % [Rules.check(d)])
		var w := P.world(["hand", "axe", "pickaxe", "torch"], false)
		Boss.enable(w, {"pebble": d, "lavatron": lava()})
		check(w.boss_defs.keys() == ["lavatron"], "left out, the other one stays")
	var odd := second()
	odd.gift.items = {"stoen": 5}
	var bag := P.world(["hand"], false)
	Boss.enable(bag, {"pebble": odd, "lavatron": lava()})
	check(bag.boss_defs.keys() == ["lavatron"], "a present that the bag does not know is a mistake")
	return true


## A game that is built on GAME-006 keeps everything that Region.frame does.
func test_the_world_goes_on() -> bool:
	for on in [false, true]:
		var w := P.world(["hand", "axe", "pickaxe", "torch", "rod"], false)
		var plain := P.world(["hand", "axe", "pickaxe", "torch", "rod"], false)
		Boss.enable(w, P.defs(), on)
		for one in [w, plain]:                               # a cast that is out, as region_rules.gd writes it
			one.fishing = {"time": 0.0, "bite": 2.0, "origin": {"x": one.state.player.x, "y": one.state.player.y}}
		for i in 240:
			Boss.frame(w, P.DT, {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}, i * 16.0)
			Region.frame(plain, P.DT, {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}, i * 16.0)
		check(str(w.fishing) == str(plain.fishing), "fishing goes on, switched %s: %s" % ["on" if on else "off", w.fishing])
	var own := P.at_door()
	var seen := []
	for i in 5:
		Boss.frame(own, P.DT, {"buttons": [], "axes": [0.0, 0.0, 0.0, 0.0]}, i * 16.0, func(w, dt, pad, now):
			seen.append(now)
			Region.frame(w, dt, pad, now))
	check(seen.size() == 5, "the game's own frame is used")
	return true


func test_the_present_by_controller_and_by_key() -> bool:
	for by in ["pad", "held", "key"]:
		var pl := P.new(P.at_door(), "quick", 1)
		pl.fight(120.0)
		pl.walk_to(Rules.gift_at(lava(), pl.w.boss), 20.0)
		var had: float = pl.w.state.player.get("jump", 0.0)
		var got := []
		if by == "key":
			Boss.key_down(pl.w, "KeyE")
			got = types(pl.frame())
		else:
			for i in (30 if by == "held" else 1): got.append_array(types(pl.frame([0])))
			got.append_array(types(pl.frame()))
		check(got == ["gift"] and bag(pl.w) == {"star": 2, "crystal": 1}, "%s: taken once (%s)" % [by, got])
		check(pl.w.state.player.get("jump", 0.0) == had, by + ": Simm does not jump as well")
	return true


func test_another_save_during_the_rest() -> bool:
	var friend := P.new(P.at_door(), "quick", 1)
	friend.fight(120.0)
	var won: String = friend.w.stored
	var out := P.world(["hand", "axe", "pickaxe", "torch"], true)
	Combat.save(out)
	for kind in ["won", "outside"]:
		var pl := P.new(P.at_door(), "child", 1)
		pl.w.state.health = 1
		pl.fight(60.0, func(): return pl.w.boss_rest != null)
		check(pl.w.boss_rest != null, "Simm has no hearts left")
		pl.w.stored = won if kind == "won" else out.stored
		Combat.reload_page(pl.w)
		for i in 180: pl.frame()
		check(pl.w.boss_rest == null, kind + ": the rest is over")
		if kind == "won":
			check(pl.w.boss.mode == "won" and pl.w.boss_body == null, "the friend stays a friend")
		else:
			check(pl.w.boss_id == "" and not pl.w.state.inCave, "outside there is no boss")
	return true


func test_bats_are_neither_lost_nor_doubled() -> bool:
	var plain := P.at_door(["hand", "axe", "pickaxe", "torch"], false)
	Combat.reload_page(plain)
	var n: int = plain.bats.size()
	var w := P.at_door()
	for i in 4:
		Combat.save(w)
		Combat.reload_page(w)
		if i % 2: Boss.enable(w, P.defs())
		Boss.frame(w, P.DT, null, i * 16.0)
	Boss.enable(w, P.defs(), false)
	check(w.bats.size() == n, "%d bats, 0.6 has %d" % [w.bats.size(), n])
	Boss.enable(w, P.defs())
	Boss.enable(w, P.defs(), false)
	check(w.bats.size() == n, "also without a load")
	return true


func test_two_bosses_in_one_cave() -> bool:
	var d := second()
	d.where = "volcano"
	d.door = [45.5, 38.5]
	var defs := P.defs()
	defs.pebble = d
	var w := P.at_door()
	Boss.enable(w, defs)
	check(w.boss_id == "lavatron", "at Lavatron's door it is Lavatron")
	w.state.player.x = 45.5 * 32
	w.state.player.y = 38.5 * 32
	Boss.frame(w, P.DT, null, 16.0)
	check(w.boss_id == "pebble", "at the other door it is the other one")
	check(w.bats.filter(func(b): return b.has("boss")).size() == 1, "one stand-in only")
	return true


## Flat ground without trees or water, for a boss of the open land.
class Meadow extends "res://fixtures/real_terrain.gd":
	func water(_x: float, _y: float) -> bool: return false
	func blocked(_w, _x: float, _y: float, _boat := false, _cave := false) -> bool: return false


## The clearing at nightfall: what 0.6 sends in the dark stays out of it, and so does a wolf that follows Simm.
func test_the_clearing_at_night() -> bool:
	var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, "tree"), "child", 4)
	var d: Dictionary = pl.w.boss_defs.tree
	var zone := Rect2(d.quiet[0][0] * 32.0, d.quiet[0][1] * 32.0, d.quiet[0][2] * 32.0, d.quiet[0][3] * 32.0)
	check(zone.encloses(Rules.hall(d).grow(48.0)) and zone.has_point(Rules.place(d.door)), "the quiet part is larger than the clearing")
	var at := Vector2(zone.position.x - 14.0, Rules.place(d.door).y)      # beside the way in
	var wolf := {"type": "wolf", "x": at.x, "y": at.y, "homeX": at.x, "homeY": at.y, "hp": 4, "dir": 0.0, "timer": 1.0, "step": 0.0}
	pl.w.animals.append(wolf)
	var chased := false
	pl.w.state.time = 290.0
	var seen := 0
	var t := 0.0
	while t < 200.0 and pl.w.boss.mode != "won":
		pl._play()
		t += pl.DT
		chased = chased or wolf.get("chasing", false) == true
		seen = maxi(seen, pl.w.zombies.filter(func(z): return not z.has("boss")).size())
		for c in pl.w.zombies + pl.w.animals:
			if not c.has("boss"): check(not zone.has_point(Vector2(c.x, c.y)), "%s stays out" % c.get("type", "a creature of the night"))
	check(pl.w.state.time > 300.0 and seen > 0, "night came, %d creatures walk in the forest" % seen)
	check(chased, "the wolf has seen Simm")
	check(pl.w.boss.mode == "won", "the fight goes on as by day")
	return true


## A boss of the open land: the same fight, with swings and with arrows, by day and into the night.
func test_a_boss_outside() -> bool:
	for tool in ["axe", "bow"]:
		var d := second()
		var w := P.world(["hand", "axe", "pickaxe", "torch", "bow"], false)
		var p := Vector2(w.state.player.x, w.state.player.y) / 32.0
		d.where = "outside"
		d.hall = [p.x - 7, p.y + 2, 14, 12]
		d.home = [p.x, p.y + 8]
		d.leash = [p.x - 1, p.y + 7, p.x + 1, p.y + 9]
		d.quiet = [d.hall]
		d.door = [p.x, p.y + 1]
		w.terrain = Meadow.new()
		w.state.time = 296.0
		var animals: int = w.animals.size()
		Boss.enable(w, {"pebble": d})
		check(w.boss_id == "pebble", "there")
		var pl := P.new(w, "child", 3)
		if tool == "bow":
			w.state.inventory.arrow = 99
			Combat.select_tool(w, Combat.TOOLS.find("bow"))
		pl.fight(200.0)
		check(w.boss.mode == "won", "%s: won outside (%s, %.0f)" % [tool, w.boss.mode, w.boss.hp])
		check(w.state.time > 300.0, "it became night on the way")
		check(w.zombies.all(func(z): return not Rules.in_hall(d, z.x, z.y)), "the night stays out of the hall")
		check(w.animals.size() == animals and not w.stored.contains("\"boss\":"), "no stand-in in the save")
		w.state.player.y -= 1200.0
		pl.frame()
		check(w.boss_id == "", "far away there is no boss")
	return true


## While it rests, its head hangs low in front. Simm stays before the face and still reaches it with a swing, from every side.
func test_simm_stands_before_the_resting_face() -> bool:
	for id in ["lavatron", "king", "tree"]:
		for side in 12:
			var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, id))
			var f: Dictionary = pl.w.boss
			var d := Vector2.from_angle(TAU * side / 12.0)
			f.mode = "tired"
			f.t = 0.0
			f.d = 60.0
			pl.w.state.player.x = f.x + d.x * 80.0
			pl.w.state.player.y = f.y + d.y * 80.0
			var was := pl.pos()
			for i in 60:
				pl.frame([], (Vector2(f.x, f.y) - pl.pos()).normalized())
				check(pl.pos().distance_to(was) < 4.0, "%s: Simm is not pushed in a jump" % id)
				was = pl.pos()
			check(pl.pos().distance_to(Vector2(f.x, f.y)) >= float(pl.w.boss_defs[id].body) - 0.1, "%s stays solid" % id)
			if side == 3: check(pl.pos().y - f.y > 48.0, "%s: before the face, not under it (%.0f px)" % [id, pl.pos().y - f.y])
			var hp: float = f.hp
			pl.press(2)
			check(f.hp < hp, "%s: a swing from side %d lands" % [id, side])
	return true


## Kristallkuningas: the whole way by controller, three kinds of players, the present, a reload.
func test_the_king_by_pad() -> bool:
	for kind in ["quick", "child", "beginner"]:
		var secs := []
		var lost := []
		var again := 0
		for seed_ in 8:
			var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, "king") if seed_ else P.world(["hand", "axe", "pickaxe", "torch"], true, "king"), kind, seed_ + 1)
			if seed_ == 0:
				check(pl.walk_in("king"), "%s walks in" % kind)
				check(pl.w.state.caveKind == "forest", "the forest mine")
			check(pl.w.boss_id == "king" and pl.w.boss.mode == "sleep", "the king sleeps in the last hall")
			var t := pl.fight(400.0)
			check(pl.w.boss.mode == "won", "%s %d wins" % [kind, seed_])
			secs.append(roundi(t))
			var ev := types(pl.events)
			lost.append(ev.count("hurt") + ev.count("fall"))
			again += ev.count("again")
			check(ev.count("stage") == 2, "two new stages")
		print("    king, %s: seconds %s, hearts lost %s, new starts %d" % [kind, secs, lost, again])
		check(again <= (0 if kind != "beginner" else 3), "%s needs few new starts (%d)" % [kind, again])
	var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, "king"), "quick", 1)
	pl.fight(200.0)
	pl.walk_to(Rules.gift_at(pl.w.boss_defs.king, pl.w.boss) + Vector2(0, 12), 6.0, 10.0)
	pl.press(0)
	check(int(pl.w.state.inventory.get("crystal", 0)) == 3 and int(pl.w.state.inventory.get("star", 0)) == 1, "three crystals and a star metal")
	Combat.reload_page(pl.w)
	pl.w.started = true
	pl.w.paused = false
	pl.frame()
	check(pl.w.boss.mode == "won" and Boss.record(pl.w, "king").gift == "taken", "a friend after a reload")
	check(Boss.record(pl.w, "lavatron").won == false, "Lavatron knows nothing of it")
	return true


## The old tree: the whole way by controller, three kinds of players, the present, a reload.
func test_the_tree_by_pad() -> bool:
	for kind in ["quick", "child", "beginner"]:
		var secs := []
		var lost := []
		var again := 0
		var met := {}
		for seed_ in 8:
			var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, "tree") if seed_ else P.world(["hand", "axe", "pickaxe", "torch"], true, "tree"), kind, seed_ + 1)
			if seed_ == 0:
				check(pl.walk_in("tree"), "%s walks in" % kind)
				check(not pl.w.state.inCave, "in the open")
			check(pl.w.boss_id == "tree" and pl.w.boss.mode == "sleep", "the tree sleeps in the clearing")
			var t := pl.fight(400.0)
			check(pl.w.boss.mode == "won", "%s %d wins" % [kind, seed_])
			secs.append(roundi(t))
			var ev := types(pl.events)
			lost.append(ev.count("hurt") + ev.count("fall"))
			again += ev.count("again")
			for e in pl.events:
				if e.get("attack", "") != "": met[e.attack] = true
			check(ev.count("stage") == 1, "one new stage")
		print("    tree, %s: seconds %s, hearts lost %s, new starts %d" % [kind, secs, lost, again])
		check(met.size() == 4, "%s meets all four attacks (%s)" % [kind, met.keys()])
		check(again <= (0 if kind != "beginner" else 3), "%s needs few new starts (%d)" % [kind, again])
	var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], true, "tree"), "quick", 1)
	pl.fight(200.0)
	pl.walk_to(Rules.gift_at(pl.w.boss_defs.tree, pl.w.boss) + Vector2(0, 12), 6.0, 10.0)
	pl.press(0)
	check(int(pl.w.state.inventory.get("magicFlower", 0)) == 3 and int(pl.w.state.inventory.get("star", 0)) == 1, "three magic flowers and a star metal")
	Combat.reload_page(pl.w)
	pl.w.started = true
	pl.w.paused = false
	pl.frame()
	check(pl.w.boss.mode == "won" and Boss.record(pl.w, "tree").gift == "taken", "a friend after a reload")
	check(Boss.record(pl.w, "lavatron").won == false, "Lavatron knows nothing of it")
	return true


## The crystal of 0.6 lies where the king lives. The first way to it stays free; afterwards the king is there, but it never pops up in sight.
func test_the_king_comes_after_the_crystal() -> bool:
	var w := P.world(["hand", "axe", "pickaxe", "torch"], true, "king")
	w.state.crystalFound = false
	var pl := P.new(w, "quick", 1)
	check(pl.walk_in("king"), "in")
	check(w.boss_id == "", "nobody in the hall on the first visit")
	pl.walk_to(Vector2(56.0, 13.2) * 32.0)
	check(Region.get_target(w).get("id", "") == "crystal", "A means the crystal")
	w.state.crystalFound = true                             # what GAME-003 does with it
	for i in 30: pl.frame()
	check(w.boss_id == "", "and nobody pops up beside Simm")
	var seen := INF
	for t in [[56.5, 19.4], [56.5, 26.0], [50.5, 28.4], [36.0, 28.4]]:
		while pl.pos().distance_to(Vector2(t[0], t[1]) * 32.0) > 6.0:
			pl.frame([], (Vector2(t[0], t[1]) * 32.0 - pl.pos()).normalized())
			if w.boss_id != "" and seen == INF: seen = pl.pos().distance_to(Vector2(w.boss.x, w.boss.y))
	check(seen < INF and seen > 320.0, "the king comes while the hall is out of sight (%.0f px)" % seen)
	pl.walk_to(Vector2(56.5, 26.0) * 32.0)
	pl.walk_to(Vector2(56.5, 19.4) * 32.0)
	check(w.boss_id == "king", "and is there on the way back")
	w.state.bosses = "broken"
	pl.frame()
	check(w.boss_id == "king", "a damaged save does not stop the frame")
	return true


## The child runs straight away from Lavatron at every mark, which is out of the door. The longer warnings after a lost try make the run longer.
func test_running_out_of_the_door_still_wins() -> bool:
	for tries in [0, 1, 3]:
		var pl := P.new(P.at_door(["hand", "axe", "pickaxe", "torch"], false))
		pl.w.state.bosses = {"lavatron": {"tries": tries}}
		Boss.enable(pl.w, P.defs())
		var t := 0.0
		var slept := 0
		var least: float = pl.w.boss.hp
		while t < 240.0 and pl.w.boss.mode != "won":
			t += P.DT
			var f: Dictionary = pl.w.boss
			var way := Vector2(f.x, f.y) - pl.pos()
			var ev := []
			if (f.mode == "warn" and f.t > 0.7) or f.mode == "strike": ev = pl.frame([], (Vector2(56.5, 24.0) * 32 - pl.pos()).normalized())
			elif way.length() > 56.0: ev = pl.frame([], way.normalized())
			else: ev = pl.frame([2] if int(t * 60.0) % 24 == 0 else [])
			slept += types(ev).count("calm")
			check(f.hp <= least, "Lavatron does not recover")
			least = f.hp
		check(pl.w.boss.mode == "won", "%d lost tries: won after %.0f s, asleep %d times in between" % [tries, t, slept])
		print("    %d lost tries: %.0f s, asleep %d times" % [tries, t, slept])
	return true


func test_a_save_in_the_middle() -> bool:
	var pl := awake()
	pl.fight(60.0, func(): return pl.w.boss.hp <= 41.0)
	var hp: float = pl.w.boss.hp
	Combat.save(pl.w)
	reload(pl.w)
	check(pl.w.boss.mode == "sleep" and absf(pl.w.boss.hp - hp) <= 1.0, "as tired as before: %.0f, %.0f" % [hp, pl.w.boss.hp])
	return true


func test_hunger_waits_in_the_hall() -> bool:
	var pl := P.new(P.at_door())
	pl.w.state.hunger = 0
	check(not types(run(pl, 40.0)).has("fall") and pl.w.state.health == 5, "at the door hunger takes no heart")
	# Whatever takes the last heart in the hall: nothing is lost.
	pl.walk_to(Rules.place([56.5, 15.0]))
	pl.w.state.day = 3
	pl.w.state.health = 1
	var own := func(w, dt, pad, now):
		Region.frame(w, dt, pad, now)
		if w.state.health == 1:
			w.invulnerable = 0.0
			Combat.damage_player(w, 1)
	var ev := Boss.frame(pl.w, P.DT, null, 99999.0, own)
	check(types(ev).has("fall") and pl.w.death == null, "the last heart in the hall is a new start: %s" % [types(ev)])
	run(pl, 2.0)
	check(pl.w.state.day == 3 and pl.w.state.inCave and pl.w.state.health == 5 and pl.w.state.hunger >= 39.0, "same day, same place, all hearts, not starving")
	return true


## The pool burns within 24 of its middle. Its rim keeps Simm out, also with a slow computer and the speed potion.
func test_the_pool_does_not_burn() -> bool:
	var pool := Vector2(51, 9) * 32.0
	for dt in [1.0 / 60.0, 1.0 / 30.0, 0.05]:
		for fast in [0, 60]:
			for i in 24:
				var from := pool + Vector2.from_angle(TAU * i / 24.0) * 70.0
				var w := P.at_door()
				if w.terrain.blocked(w, from.x, from.y, false, true): continue
				w.state.player.x = from.x
				w.state.player.y = from.y
				w.state.effects.speed = fast
				w.boss.mode = "sleep"
				for k in int(2.0 / dt):
					var way := (pool - Vector2(w.state.player.x, w.state.player.y)).normalized()
					Boss.frame(w, dt, {"buttons": [], "axes": [way.x, way.y, 0.0, 0.0]}, k * dt * 1000.0)
				check(w.state.health == 5, "from %d degrees, %.3f s, speed %d" % [i * 15, dt, fast])
	return true


func test_a_thing_beside_the_friend() -> bool:
	var pl := awake(56.5, 14.4)
	pl.w.boss.x += 40.0
	beaten(pl)
	until(pl, "friend")
	pl.walk_to(Vector2(pl.w.boss.x + 50.0, pl.w.boss.y - 20.0), 4.0)
	check(pl.pos().distance_to(Rules.gift_at(lava(), pl.w.boss)) > Boss.GIFT_REACH and Boss.target(pl.w).is_empty() and types(pl.press(0)).is_empty(),
		"no greeting before the present is taken")
	pl.walk_to(Rules.gift_at(lava(), pl.w.boss), 20.0)
	pl.press(0)
	pl.walk_to(Vector2(pl.w.boss.x + 48.0, pl.w.boss.y), 4.0)
	pl.w.state.drops.append({"id": "wood", "amount": 1, "x": pl.pos().x + 8.0, "y": pl.pos().y, "inCave": true, "caveKind": "volcano", "room": null})
	var wood: int = pl.w.state.inventory.wood
	check(Boss.target(pl.w).is_empty(), "a thing that lies there goes before the greeting")
	pl.press(0)
	check(pl.w.state.inventory.wood == wood + 1, "A picks it up")
	check(types(pl.press(0)) == ["greet"], "then A greets")
	return true


func test_no_bats_on_the_way() -> bool:
	var pl := P.new(P.world())
	check(pl.walk_in(), "at the hall")
	check(pl.w.state.health == 5, "no bite on the way")
	var still := P.new(P.world(["hand", "axe", "pickaxe", "torch"]))
	Region.enter_cave(still.w, "volcano")
	run(still, 40.0)
	check(still.w.state.health == 5 and still.w.state.inCave, "a child who only looks around at the entrance is left alone")
	return true


func test_same_seed_same_fight() -> bool:
	var a := P.new(P.at_door(), "beginner", 9)
	var b := P.new(P.at_door(), "beginner", 9)
	a.fight(60.0)
	b.fight(60.0)
	check(str(a.events) == str(b.events) and a.events.size() > 20, "the same visit twice")
	return true


# ------------------------------------------------------------------------------------------------ what a second look found on 28 December

const ALL_TOOLS := ["hand", "axe", "pickaxe", "bow", "torch"]


## How far Simm comes in one second of walking, in the best of 16 directions.
func can_walk(pl: P) -> float:
	var a := pl.pos()
	var far := 0.0
	for i in 16:
		pl.w.state.player.x = a.x
		pl.w.state.player.y = a.y
		for k in 60: pl.frame([], Vector2.from_angle(TAU * i / 16.0))
		far = maxf(far, pl.pos().distance_to(a))
	pl.w.state.player.x = a.x
	pl.w.state.player.y = a.y
	return far


## Outside a child may build where the door of the hall is. Simm wakes up beside the thing then, not in it.
func test_a_chest_in_the_door() -> bool:
	var door := P.defs().tree.door as Array
	for type in ["chest", "table", "bed", "wall"]:
		for wide in [0, 1]:
			var w := P.world(ALL_TOOLS, false, "tree")
			for dy in range(-wide, wide + 1):
				for dx in range(-wide, wide + 1):
					w.state.buildings.append({"id": "b%d%d" % [dx, dy], "x": int(door[0]) + dx, "y": int(door[1]) + dy, "type": type, "paidWood": 2, "hp": 3})
			Boss.enable(w, P.defs(), true)
			var pl := P.new(w, "child", 1)
			w.state.player.x = 38.0 * 32.0
			w.state.player.y = 51.0 * 32.0
			pl.frame()
			w.state.health = 1
			Boss._fall(w, "tree")
			for i in 400: pl.frame()
			var at := pl.pos()
			check(w.boss_rest == null and not Combat.blocked(w, at.x, at.y), "%s, %d round it: Simm stands free" % [type, wide])
			check(not Rules.in_hall(w.boss_defs.tree, at.x, at.y) and at.distance_to(Rules.place(door)) < 130.0, "%s, %d: near the door, outside the hall (%s)" % [type, wide, at / 32.0])
			check(can_walk(pl) > 60.0, "%s, %d: Simm can walk away" % [type, wide])
	return true


func test_a_chest_beside_the_resting_tree() -> bool:
	for type in ["chest", "table", "wall"]:
		var w := P.at_door(ALL_TOOLS, false, "tree")
		w.state.buildings.append({"id": "b2", "x": 41, "y": 52, "type": type, "hp": 3})
		Boss.enable(w, P.defs(), true)
		var pl := P.new(w, "child", 1)
		w.state.player.x = w.boss.x
		w.state.player.y = w.boss.y + 36.0
		w.boss.mode = "tired"
		w.boss.d = 4.8
		w.boss.t = 0.0
		check(not Combat.blocked(w, pl.pos().x, pl.pos().y), "Simm stands between the two")
		for i in 240: pl.frame()
		check(not Combat.blocked(w, pl.pos().x, pl.pos().y), "%s: the head that comes down does not push Simm into it" % type)
		w.boss.mode = "won"
		check(can_walk(pl) > 30.0, "%s: Simm can walk away" % type)
	return true


## A boss answers only in its hall. So an arrow that is shot from outside does nothing: no win without a fight.
func test_no_arrows_from_outside() -> bool:
	for id in ["tree", "king", "lavatron"]:
		var w := P.at_door(ALL_TOOLS, true, id)
		Combat.select_tool(w, 3)
		var pl := P.new(w, "child", 1)
		var health: float = w.boss.hp
		for i in 60 * 40:
			var d := (Vector2(w.boss.x, w.boss.y) - pl.pos()).normalized()
			w.aim = {"x": d.x, "y": d.y}
			pl.frame([7] if i % 78 < 72 else [])
		check(w.boss.mode == "sleep" and w.boss.hp == health, "%s sleeps on" % id)
	return true


## 0.6 has no pause between two arrows. Here they count as often as swings, so the fight stays a fight.
func test_fast_tapping_with_the_bow() -> bool:
	for id in ["tree", "king", "lavatron"]:
		var w := P.at_door(ALL_TOOLS, true, id)
		Combat.select_tool(w, 3)
		var pl := P.new(w, "child", 1)
		var last := -1.0
		var least := 9.0
		var t := 0.0
		var n := 0
		while t < 200.0 and w.boss.mode != "won":
			var b := Vector2(w.boss.x, w.boss.y)
			var marks := Rules.marks(w.boss)
			var way := Vector2.ZERO
			if marks.shapes.size(): way = pl._out(marks.shapes, pl.pos())
			elif pl.pos().distance_to(b) > 80.0: way = (b - pl.pos()).normalized()
			var d := (b - pl.pos()).normalized()
			if way == Vector2.ZERO: w.aim = {"x": d.x, "y": d.y}
			pl.now += P.DT * 1000.0
			n += 1
			for e in Boss.frame(w, P.DT, {"buttons": [2] if n % 8 < 2 else [], "axes": [way.x, way.y, d.x, d.y]}, pl.now):
				pl.events.append(e)
				if e.type == "knock":
					if last >= 0.0: least = minf(least, t - last)
					last = t
			t += P.DT
		var seen := types(pl.events)
		check(w.boss.mode == "won" and least >= 0.33, "%s: %.2f s between two knocks" % [id, least])
		check(seen.count("warn") >= 4 and seen.has("tired"), "%s: %d warnings before the win" % [id, seen.count("warn")])
		print("    %s, bow tapped 7.5 times a second: %.0f s, %d warnings" % [id, t, seen.count("warn")])
	return true


## The own house may stand in the clearing. Stepping out of it is not a page load: Simm stays before the house.
func test_out_of_a_house_in_the_clearing() -> bool:
	var w := P.world(ALL_TOOLS, true, "tree")
	var pl := P.new(w, "child", 1)
	pl.frame()
	Combat.enter_house(w, "h", {"x": 36.5 * 32.0, "y": 55.0 * 32.0})
	pl.frame()
	check(w.boss_id == "", "no boss in the house")
	Combat.leave_house(w)
	var at := pl.pos()
	pl.frame()
	check(w.boss_id == "tree" and w.boss.mode == "sleep", "the tree sleeps")
	check(pl.pos().distance_to(at) < 4.0, "Simm stands before the house")
	Combat.save(w)
	Region.reload_world(w)
	w.started = true
	Boss.enable(w, P.defs(), true)
	check(not Rules.in_hall(w.boss_defs.tree, pl.pos().x, pl.pos().y), "a page load still starts at the door")
	return true


func test_a_key_held_through_the_dark() -> bool:
	var pl := P.new(P.at_door(ALL_TOOLS, true, "tree"))
	var w := pl.w
	w.state.player.x = 38.0 * 32.0
	pl.frame()
	w.state.health = 1
	Boss._fall(w, "tree")
	Boss.key_down(w, "KeyA")
	var t := 0.0
	while w.boss_rest != null and t < 10.0:
		Boss.frame(w, P.DT, null, 1000.0 + t * 1000.0)
		t += P.DT
	var at := pl.pos()
	for i in 30: Boss.frame(w, P.DT, null, 20000.0 + i * 16.0)
	check(pl.pos().x < at.x - 20.0, "Simm walks on while A is still held (%.0f)" % (at.x - pl.pos().x))
	Region.key_up(w, "KeyA")
	at = pl.pos()
	for i in 30: Boss.frame(w, P.DT, null, 30000.0 + i * 16.0)
	check(pl.pos().distance_to(at) < 1.0, "and stops when it is let go")
	return true
