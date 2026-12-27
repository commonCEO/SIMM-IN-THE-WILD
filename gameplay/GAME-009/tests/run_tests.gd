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
	"test_same_seed_same_fight",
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
	check(defs.keys() == ["lavatron"], "Lavatron is the only boss so far")
	var t := Terrain.new()
	var w := P.at_door()
	for id in defs:
		var d: Dictionary = defs[id]
		var room := Rules.hall(d)
		check(room.has_point(Rules.place(d.home)), id + ": home in the hall")
		check(not room.has_point(Rules.place(d.door)), id + ": the door is outside the hall")
		for c in [[d.leash[0], d.leash[1]], [d.leash[2], d.leash[3]]]:
			check(room.grow(-float(d.body) - 60.0).has_point(Rules.place(c)), id + ": Simm fits between the boss and every wall")
		var door := Rules.place(d.door)
		check(not t.blocked(w, door.x, door.y, false, true), id + ": the door is free")
		check(d.stages[0].from == 1.0, id + ": the first stage starts full")
		for i in range(1, d.stages.size()):
			check(d.stages[i].from < d.stages[i - 1].from and d.stages[i].from > 0, id + ": stages go down")
		for s in d.stages:
			for e in s.pattern:
				for n in ([e.near, e.far] if e is Dictionary else [e]):
					check(d.attacks.has(n), id + ": attack " + str(n))
		for n in d.attacks:
			var a: Dictionary = d.attacks[n]
			check(a.shape in ["ringSimm", "ringSelf", "strip", "drops"], id + ": shape of " + n)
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
			Combat.frame(w, P.DT, pad, i * 16.0)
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
	for bad in [null, 5, "x", [], {}, {"won": "yes", "gift": 3, "tries": "many", "stage": null}, {"tries": NAN, "stage": INF, "at": [1]}, {"stage": 99, "tries": -4}]:
		var r := Rules.record(bad)
		check(r.keys() == ["won", "gift", "tries", "stage", "day", "at"] and not r.won and r.gift == "none" and r.tries >= 0, "a fresh record from " + str(bad))
		var f := Rules.open(lava(), r)
		check(f.mode == "sleep" and f.hp > 0.0, "the fight opens from " + str(bad))
	check(Rules.record({"won": true, "gift": "none"}).gift == "waiting", "won without a gift: it still waits")
	check(Rules.record({"won": true, "gift": "taken"}).gift == "taken", "taken stays taken")
	check(Rules.record({"won": false, "gift": "taken"}).gift == "none", "no gift without a win")
	var w := P.at_door([ "hand", "axe", "pickaxe", "torch"], false)
	w.state.bosses = "broken"
	Boss.enable(w, P.defs(), true)
	check(w.boss.mode == "sleep", "a broken list of bosses")
	return true


# ------------------------------------------------------------------------------------------------ fair warnings

## The time that is left to think: for every attack, for Lavatron at the middle and at the four ends of its walk, for every place of
## the hall where Simm can stand, the warning minus the shortest walk (around walls and Lavatron) out of the painted marks.
func test_every_mark_can_be_left_in_time() -> bool:
	var d := lava()
	var t := Terrain.new()
	var w := P.at_door()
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
				var ok: bool = not t.blocked(w, q.x, q.y, false, true) and q.distance_to(boss) >= d.body
				for r in d.rims:
					ok = ok and q.distance_to(Vector2(r[0], r[1]) * 32.0) >= r[2]
				if ok:
					free[Vector2i(i, j)] = q
		check(free.size() > 700, "the hall is measured (%d places)" % free.size())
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
		check(worst.has(name) and worst[name] >= 0.8, "%s leaves %.2f s to think" % [name, worst.get(name, -1.0)])
	print("    seconds to think, worst place: ", worst.keys().map(func(k): return "%s %.2f" % [k, worst[k]]))
	return true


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
				check(Rules.hit_by(pl.w.boss, pl.pos().x, pl.pos().y) or pl.w.boss.shapes.is_empty(), "hurt inside a mark")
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
	check(w.death == null and w.state.health == 1, "0.6's way back to the camp does not start")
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
	check(w.boss.mode == "sleep" and w.boss.hp == 60.0, "Lavatron sleeps again")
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
	var ev := run(pl, 3.0)
	check(types(ev).has("calm") and not types(ev).has("hurt"), "it calms down: %s" % [types(ev)])
	check(pl.w.boss.mode == "sleep" and pl.w.boss.hp == 30.0, "and sleeps with the health of its stage")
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
	check(types(pl.press(0)) == ["a:gift"], "taken")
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
		check(types(pl.press(0)) == ["a:full"], "full with %d free places" % slots)
		check(bag(w) == was and w.state.xp == xp and Boss.record(w, "lavatron").gift == "waiting", "all or nothing with %d free places" % slots)
	reload(w)
	check(Boss.record(w, "lavatron").gift == "waiting" and w.boss.mode == "won", "it waits over a reload")
	w.state.inventory.wood = 0
	w.started = true
	pl.walk_to(Rules.gift_at(lava(), w.boss), 20.0)
	check(types(pl.press(0)) == ["a:gift"] and bag(w) == {"star": 2, "crystal": 1}, "with room it is taken")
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
	check(types(pl.press(0)) == ["a:gift"], "taken")
	for i in 3:
		reload(w)
		w.started = true
		check(bag(w) == {"star": 2, "crystal": 1}, "still in the bag after reload %d" % i)
		check(types(pl.press(0)) != ["a:gift"] and bag(w) == {"star": 2, "crystal": 1}, "not given twice")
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
	pl.walk_to(at + Vector2(-44, 0), 4.0)
	check(Boss.target(pl.w).get("kind", "") == "friend" and types(pl.press(0)) == ["a:friend"], "A greets the friend")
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
	check(w.bats.size() == plain.bats.size() - 1, "two bats of the hall away, one body in their place")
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
	check(w.log.has("interact") and Boss.interact(w) == "gift", "E takes the gift")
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
	var defs: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/second_boss.json")).bosses
	defs.merge(P.defs())
	var w := P.world(["hand", "axe", "pickaxe", "torch"], false)
	Region.enter_cave(w, "cave")
	w.state.player.x = 45.5 * 32
	w.state.player.y = 38.5 * 32
	Boss.enable(w, defs, true)
	check(w.boss_id == "pebble" and w.boss.max == 9.0, "the other cave has the other boss")
	var pl := P.new(w, "child", 2)
	pl.fight(120.0)
	check(w.boss.mode == "won", "the same rules carry a boss with three stages")
	pl.walk_to(Rules.gift_at(defs.pebble, w.boss), 20.0)
	pl.press(0)
	check(bag(w).get("stone", 0) == 5, "its own gift")
	check(Boss.record(w, "pebble").gift == "taken" and not Boss.record(w, "lavatron").won, "each has its own record")
	return true


func test_same_seed_same_fight() -> bool:
	var a := P.new(P.at_door(), "beginner", 9)
	var b := P.new(P.at_door(), "beginner", 9)
	a.fight(60.0)
	b.fight(60.0)
	check(str(a.events) == str(b.events) and a.events.size() > 20, "the same visit twice")
	return true
