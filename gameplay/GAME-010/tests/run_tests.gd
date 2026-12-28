extends SceneTree
## GAME-010 headless tests. From gameplay/GAME-010 run:
##   godot --headless --path . --script res://tests/run_tests.gd            words after -- run only the tests with one of them in the name
## Exit code 0 when every check passes, 1 otherwise. A test that stops on a script error returns null and counts as failed.

const Moss := preload("res://moss_world.gd")
const Night := preload("res://night.gd")
const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Boss := preload("res://boss_world.gd")
const Terrain := preload("res://fixtures/real_terrain.gd")

const DT := 1.0 / 60.0
const ITEMS := ["bone", "cloth", "fang", "fur", "frostShard", "trollMoss", "gold", "banana", "salve", "wood", "stone", "berries", "crystal",
	"star", "herbs", "meat", "roast", "stew", "ironOre", "copperOre", "iron", "copper", "slab", "fish", "cookedFish", "carrot",
	"potato", "magicFlower", "healPotion", "speedPotion", "peacePotion", "water", "pearl", "fiber", "sand", "glass", "bakedPotato"]      # model.js:5
const TOOLS := {"hand": 0, "axe": 1, "pickaxe": 2, "bow": 3, "torch": 4, "rod": 5}
const CAMP := Vector2(31, 30) * 32.0          # an open meadow beside the first camp

var failures: Array = []
var checks := 0
var current := ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var words := OS.get_cmdline_user_args()
	var ran := 0
	for m in get_script().get_script_method_list():
		var t: String = m.name
		if not t.begins_with("test_") or words.size() and not Array(words).any(func(x): return t.contains(x)): continue
		current = t
		ran += 1
		var before := failures.size()
		if call(t) != true: failures.append(t + ": did not finish")
		print("%s %s" % ["ok  " if failures.size() == before else "FAIL", t])
	for f in failures: print("  FAILED ", f)
	print("GAME-010: %d tests, %d checks, %d failed" % [ran, checks, failures.size()])
	quit(0 if failures.is_empty() and ran > 0 else 1)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok and not failures.has(current + ": " + what): failures.append(current + ": " + what)


# ---------------------------------------------------------------------------------------------- help

func world(at := CAMP, time := 299.5, tool := "axe", on := true) -> Dictionary:
	var st := Combat.fresh_state(ITEMS)
	st.tools = TOOLS.keys()
	st.player.x = at.x
	st.player.y = at.y
	st.time = time
	st.meteorArrived = true
	var w := Combat.new_world(st, Terrain.new(), {}, ITEMS)
	Region.add_region_fields(w)
	Combat.build_bats(w)
	Combat.start(w)
	w.tool = TOOLS[tool]
	w.now = 0.0
	if on: Moss.enable(w)
	return w


func go(w: Dictionary, seconds: float, pad = null, each := Callable()) -> Array:
	var all := []
	for i in roundi(seconds / DT):
		w.now += DT * 1000.0
		all.append_array(Moss.frame(w, DT, pad, w.now))
		if each.is_valid(): each.call()
	return all


func kinds(ev: Array) -> Array:
	return ev.map(func(e): return e.kind)


func far(w: Dictionary, m: Dictionary) -> float:
	return Vector2(m.x - w.state.player.x, m.y - w.state.player.y).length()


func put(w: Dictionary, n: int, off: Vector2, state := "walk") -> Dictionary:
	# creature n stands here now, the others are mist for a long time
	var list: Array = w.moss.night.list
	for e in list:
		e.state = "mist"
		e.melt = 1.0
		e.t = -1000.0
	var e: Dictionary = list[n]
	e.state = state
	e.melt = 0.0
	e.t = 0.0
	e.at = (Vector2(w.state.player.x, w.state.player.y) + off) * Moss.PX
	Moss._stand(w)
	return e


func pad(buttons := [], x := 0.0, y := 0.0) -> Dictionary:
	return {"buttons": buttons, "axes": [x, y, 0.0, 0.0]}


# ---------------------------------------------------------------------------------------------- the pieces

func test_borrowed_files_unchanged() -> bool:
	var want: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/borrowed.json"))
	for f in want.files:
		check(FileAccess.get_sha256("res://" + f) == want.files[f][1], f + " differs from the recorded copy")
		var there := ProjectSettings.globalize_path("res://").path_join("..").path_join(want.files[f][0])
		if FileAccess.file_exists(there): check(FileAccess.get_sha256(there) == want.files[f][1], f + " differs from " + want.files[f][0])
	check(want.files.size() == 9, "nine borrowed files")
	return true


func test_off_is_browser_0_6() -> bool:
	var a := world(CAMP, 290.0, "axe", false)
	var b := world(CAMP, 290.0, "axe", false)
	Moss.enable(b)
	Moss.enable(b, false)
	var figures := 0
	for i in 60 * 80:
		figures = maxi(figures, a.zombies.size())
		var p = pad([2] if i % 50 == 0 else [], sin(i / 90.0), cos(i / 70.0))
		Region.frame(a, DT, p, i * DT * 1000.0)
		check(Moss.frame(b, DT, p, i * DT * 1000.0).is_empty(), "no events while it is off")
		if i % 60 == 0: check(JSON.stringify([a.state, a.zombies, a.log]) == JSON.stringify([b.state, b.zombies, b.log]), "the same as 0.6 at frame %d" % i)
	check(a.log.size() > 0 and figures > 0, "the world of 0.6 has its figures")
	return true


func test_no_human_figure_ever() -> bool:
	for at in [CAMP, Vector2(60, 60) * 32, Vector2(94, 30) * 32, Vector2(110, 58) * 32, Vector2(54, 105) * 32]:
		var w := world(at, 298.0)
		var most := [0]
		go(w, 66.0, pad([], 0.0, 0.0), func():
			check(w.zombies.all(func(z): return z.has("moss")), "only stand-ins in the list of 0.6")
			check(w.zombies.size() <= 4 and Moss.creatures(w).size() <= 4, "four at most")
			most[0] = maxi(most[0], Moss.creatures(w).size()))
		check(most[0] >= 3, "they come at %s: %d" % [at / 32, most[0]])
		check(w.state.time < 300 and Moss.creatures(w).is_empty(), "nobody is there in the morning")
	var l := world(CAMP, 310.0)                                      # a game that is loaded at night
	check(l.zombies.is_empty(), "the four of start() are gone at once")
	return true


func test_numbers_of_0_6() -> bool:
	var w := world()
	var ev := go(w, 0.6)
	check(kinds(ev) == ["night"] and not ev[0].calm, "nightfall")
	check(Moss.creatures(w).is_empty(), "nobody in the first moment")
	var first := [0.0]
	ev = go(w, 5.0)
	var came := ev.filter(func(e): return e.kind == "shape")
	check(came.size() == 4, "four take shape")
	var sides := []
	for e in came:
		var d := Vector2(e.x - CAMP.x, e.y - CAMP.y)
		check(absf(d.length() - 260.0) < 1.0, "260 px from Simm: %.1f" % d.length())
		sides.append(posmod(roundi(d.angle() / (PI / 2)), 4))
	sides.sort()
	check(sides == [0, 1, 2, 3], "one from each side: %s" % [sides])
	var e: Dictionary = put(w, 0, Vector2(200, 0))
	var x: float = e.at.x
	go(w, 2.0)
	check(absf((x - e.at.x) / Moss.PX / 2.0 - 23.0) < 0.5, "23 px a second: %.2f" % ((x - e.at.x) / Moss.PX / 2.0))
	check(absf(e.body.x - e.at.x / Moss.PX) < 0.01, "the stand-in is where the creature is")
	return true


func test_a_touch_costs_one_heart() -> bool:
	var w := world()
	go(w, 1.0)
	put(w, 1, Vector2(0, 60))
	var ev := go(w, 3.0)
	check(kinds(ev) == ["touch", "mist"], "touch, then mist: %s" % [kinds(ev)])
	check(w.state.health == 4, "one heart: %s" % w.state.health)
	check(w.log.has("sound:hurt") or str(w.log).contains("hurt"), "the sound of 0.6")
	var g := world()                                                  # guardian: three safe seconds
	g.state.skills.guardian = 1
	go(g, 1.0)
	put(g, 1, Vector2(0, 26))
	go(g, 0.2)
	check(g.state.health == 4 and g.invulnerable > 2.7, "three seconds with guardian: %.2f" % g.invulnerable)
	var s := world()                                                  # something else has just hurt Simm: the safe seconds count for all
	go(s, 1.0)
	s.invulnerable = 1.0
	put(s, 1, Vector2(0, 20))
	check(go(s, 0.9).is_empty() and s.state.health == 5, "no touch in the safe seconds")
	check(kinds(go(s, 0.3)) == ["touch"] and s.state.health == 4, "then it touches")
	# all night without moving: never more hearts than in 0.6
	var a := world(CAMP, 299.0)
	var b := world(CAMP, 299.0, "axe", false)
	a.state.health = 1000
	b.state.health = 1000
	go(a, 58.0)
	go(b, 58.0)
	check(a.state.health < 1000, "standing still in the dark costs hearts")
	check(a.state.health > b.state.health, "but fewer than in 0.6: %d and %d" % [1000 - a.state.health, 1000 - b.state.health])
	print("     a night without moving: %d hearts here, %d in 0.6" % [1000 - a.state.health, 1000 - b.state.health])
	return true


func test_the_torch() -> bool:
	var w := world(CAMP, 299.0, "torch")
	var near := [INF]
	var ev := go(w, 58.0, null, func():
		for m in Moss.creatures(w): near[0] = minf(near[0], far(w, m)))
	check(w.state.health == 5, "no heart is lost with the torch")
	check(near[0] > 108.0, "none comes nearer than the light: %.1f" % near[0])
	check(not kinds(ev).has("touch"), "no touch")
	var m := world()                                                   # the torch comes into the hand while one is near
	go(m, 1.0)
	put(m, 2, Vector2(-60, 0))
	Combat.select_tool(m, TOOLS.torch)
	ev = go(m, 1.5)
	check(kinds(ev) == ["oh", "mist"], "it melts: %s" % [kinds(ev)])
	check(Moss.creatures(m).is_empty(), "only mist")
	return true


func test_the_fire() -> bool:
	for fuel in [500.0, 0.0]:
		var w := world(CAMP, 299.0)
		w.state.buildings.append({"type": "fire", "x": 31, "y": 29, "fuel": fuel})
		w.state.health = 1000
		go(w, 58.0)
		check((w.state.health == 1000) == (fuel > 0.0), "a fire with %d fuel: %s hearts" % [fuel, w.state.health])
	var l := world(CAMP, 299.0)
	l.state.buildings.append({"type": "yardLamp", "x": 31, "y": 29})
	l.state.health = 1000
	go(l, 58.0)
	check(l.state.health == 1000, "a lamp protects as far as a torch")
	return true


func test_home_protects() -> bool:
	var w := world()
	go(w, 6.0)
	w.terrain.sheltered = true
	var was := Moss.creatures(w).map(func(m): return [m.x, m.y])
	go(w, 20.0)
	check(was.size() == 4 and Moss.creatures(w).map(func(m): return [m.x, m.y]) == was, "behind closed walls nobody moves")
	check(w.state.health == 5, "and nobody touches")
	return true


func test_two_hits_by_controller() -> bool:
	var w := world()
	go(w, 1.0)
	var xp: float = w.state.xp
	put(w, 0, Vector2(48, 0))
	go(w, 0.02, pad())
	var ev := go(w, 0.02, pad([2]))
	check(kinds(ev) == ["hit"], "the first hit: %s" % [kinds(ev)])
	check(far(w, Moss.creatures(w)[0]) > 60.0, "it hops back")
	check(w.state.drops.is_empty() and w.state.xp == xp, "nothing yet")
	put(w, 0, Vector2(44, 0))
	go(w, 0.4, pad())
	ev = go(w, 0.02, pad([2]))
	check(kinds(ev) == ["last"], "the second hit: %s" % [kinds(ev)])
	check(w.state.xp == xp + 8, "8 XP: %s" % (w.state.xp - xp))
	var got := {}
	for d in w.state.drops: got[d.id] = d.amount
	check(got == {"cloth": 2, "bone": 1}, "the loot of 0.6: %s" % [got])
	check(w.zombies.is_empty(), "it cannot be hit again")
	go(w, 20.0)
	check(w.moss.night.list.size() == 3, "it does not come back this night")
	check(w.state.health == 5, "and it did not hurt")
	return true


func test_hits_from_every_side() -> bool:
	# the stand-in must never make 0.6 take a heart, wherever Simm looks and however fast Simm walks
	for i in 16:
		for d in [2.0, 20.0, 40.0, 50.0]:
			for look in 8:
				var w := world(CAMP, 305.0)
				go(w, 0.1)
				w.state.effects.speed = 100
				w.invulnerable = 0.0
				var e: Dictionary = put(w, 0, Vector2.from_angle(TAU * i / 16) * d, "oh")
				e.poof = true                                        # this one cannot touch: whatever hurts comes from 0.6
				w.aim = {"x": cos(TAU * look / 8), "y": sin(TAU * look / 8)}
				var ev := []
				for k in 3:                                          # long frames
					w.now += 50.0
					var way := Vector2.from_angle(TAU * i / 16)
					ev += Moss.frame(w, 0.05, pad([2] if k == 0 else [], way.x, way.y), w.now)
				check(kinds(ev).has("hit"), "a swing at %d px reaches it" % d)
				check(w.state.health == 5, "no heart at %d px, side %d, look %d" % [d, i, look])
	return true


func test_stronger_and_wrong_hits() -> bool:
	for how in ["combat", "axe", "none"]:
		var w := world()
		go(w, 1.0)
		if how == "combat": w.state.skills.combat = 1
		if how == "axe": w.state.gear = {"axe": true}
		put(w, 0, Vector2(40, 0))
		var ev := go(w, 0.02, pad([2]))
		check(kinds(ev) == ["last" if how != "none" else "hit"], "%s: %s" % [how, kinds(ev)])
	var f := world()
	go(f, 1.0)
	put(f, 0, Vector2(56, 0))
	check(go(f, 0.02, pad([2])).is_empty(), "56 px is too far")
	for i in 24:                                                     # the nearer one of two is hit, both nearer than a stand-in may come
		var pair := [1, 3] if i % 2 else [3, 1]
		var t := world()
		go(t, 1.0)
		t.invulnerable = 9.0
		put(t, pair[1], Vector2.from_angle(i * 0.7) * 40)
		var two: Dictionary = t.moss.night.list[pair[0]]
		two.merge({"state": "walk", "melt": 0.0, "at": (CAMP + Vector2.from_angle(i * 0.7 + 2.0 + i * 0.05) * 27) * Moss.PX}, true)
		go(t, 0.02, pad())
		go(t, 0.02, pad([2]))
		check(two.hits == 1 and t.moss.night.list[pair[1]].hits == 0, "the nearest one is hit, %s" % [pair])
	return true


func test_arrows() -> bool:
	var w := world(CAMP, 299.5, "bow")
	w.state.inventory.wood = 20
	w.state.inventory.arrow = 10
	go(w, 1.0)
	var e := put(w, 0, Vector2(150, 0))
	w.arrows.append({"x": w.state.player.x, "y": w.state.player.y - 10, "vx": 340.0, "vy": 0.0, "remaining": 300.0, "damage": 1.0, "inCave": false})
	var ev := go(w, 0.6)
	check(kinds(ev) == ["hit"] and e.hits == 1, "an arrow is a hit: %s" % [kinds(ev)])
	check(w.arrows.is_empty(), "the arrow is used up")
	w.arrows.append({"x": w.state.player.x, "y": w.state.player.y - 10, "vx": 340.0, "vy": 0.0, "remaining": 300.0, "damage": 1.5, "inCave": false})
	ev = go(w, 0.9)
	check(kinds(ev).has("last"), "the second one ends it: %s" % [kinds(ev)])
	return true


func test_calm() -> bool:
	var w := world()
	Moss.set_calm(w, true)
	var ev := go(w, 59.0, null, func(): check(Moss.creatures(w).is_empty() and w.zombies.is_empty(), "nobody comes"))
	check(kinds(ev) == ["night"] and ev[0].calm and Moss.is_calm(w), "only the word that night has come: %s" % [kinds(ev)])
	check(w.state.health == 5, "no heart is lost")
	var m := world()                                                  # switched on in the middle of a night
	go(m, 6.0)
	check(Moss.creatures(m).size() == 4, "four are there")
	Moss.set_calm(m, true)
	ev = go(m, 1.2)
	check(kinds(ev) == ["leave", "leave", "leave", "leave"] and Moss.creatures(m).is_empty(), "they melt away: %s" % [kinds(ev)])
	check(m.state.drops.is_empty(), "without loot")
	return true


func test_no_hearts_left() -> bool:
	var w := world()
	w.state.health = 1
	w.state.inventory.wood = 7
	go(w, 1.0)
	put(w, 0, Vector2(26, 0))
	go(w, 0.3)
	check(w.death != null, "the dark moment of 0.6 begins")
	go(w, 3.0)
	check(w.death == null and w.state.day == 2 and w.state.time < 5 and w.state.health == 5, "the next morning, healthy")
	check(w.state.inventory.wood == 7, "everything is still there")
	check(Moss.creatures(w).is_empty() and w.zombies.is_empty(), "nobody waits")
	return true


func test_cave_and_house() -> bool:
	var w := world()
	go(w, 6.0)
	check(Moss.creatures(w).size() == 4, "four outside")
	Combat.enter_house(w, "home", {"x": CAMP.x, "y": CAMP.y})
	go(w, 5.0)
	check(Moss.creatures(w).is_empty() and w.zombies.is_empty() and w.state.health == 5, "nobody in the house")
	Combat.leave_house(w)
	var ev := go(w, 1.8)
	check(not kinds(ev).has("shape"), "nobody waits at the door")
	ev = go(w, 4.0)
	check(ev.filter(func(e): return e.kind == "shape").size() == 4, "then they come again")
	Region.enter_cave(w, "forest")
	w.invulnerable = 100.0
	go(w, 5.0)
	check(Moss.creatures(w).is_empty() and w.zombies.is_empty(), "nobody in the cave")
	go(w, 60.0 - w.state.time + 300.0)                               # the day begins while Simm is in the cave
	Region.exit_cave(w)
	go(w, 6.0)
	check(w.state.time < 300 and w.moss.night.list.is_empty() and Moss.creatures(w).is_empty(), "and nobody by day")
	return true


func test_another_save() -> bool:
	var w := world()
	go(w, 6.0)
	Combat.save(w)
	Combat.reload_page(w)
	if not w.started: Combat.start(w)
	w.now += 16.0
	Moss.frame(w, DT, null, w.now)
	check(w.zombies.is_empty() and Moss.creatures(w).is_empty(), "after loading nobody is there yet, and no human figure")
	var ev := go(w, 6.0)
	check(ev.filter(func(e): return e.kind == "shape").size() == 4, "then the night begins anew")
	check(not str(w.stored).contains("moss"), "nothing of it stands in the save")
	return true


func test_pause_and_building() -> bool:
	var w := world()
	go(w, 6.0)
	var was := JSON.stringify(Moss.creatures(w))
	Combat.open_modal(w, "bag")
	go(w, 5.0)
	check(JSON.stringify(Moss.creatures(w)) == was, "a page stops everything")
	Combat.close_modal(w)
	w.build_type = "wall"
	var at := Moss.creatures(w).map(func(m): return [m.x, m.y])
	go(w, 5.0)
	check(Moss.creatures(w).map(func(m): return [m.x, m.y]) == at, "they wait while Simm builds")
	w.build_type = null
	go(w, 1.0)
	check(Moss.creatures(w).map(func(m): return [m.x, m.y]) != at, "then they walk on")
	return true


func test_nups_slows_them() -> bool:
	var v := []
	for star in [-1, 0, 3]:
		var w := world()
		go(w, 1.0)
		if star >= 0:
			w.state.alienFriend = true
			w.state.alienFollowing = true
			w.state.skills.star = star
			w.state.alien = {"x": CAMP.x, "y": CAMP.y, "inCave": false}
		var e := put(w, 0, Vector2(60, 0))
		var x: float = e.at.x
		go(w, 1.0)
		v.append((x - e.at.x) / Moss.PX)
	check(absf(v[0] - 23.0) < 0.5 and absf(v[1] - 23.0 * 0.6) < 0.5 and absf(v[2] - 23.0 * 0.36) < 0.5, "23, 13.8 and 8.3 px a second: %s" % [v])
	return true


func test_together_with_the_bosses() -> bool:
	# the clearing of the old tree at night: its hall stays quiet, and the boss keeps its own stand-in
	var defs: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/bosses.json")).bosses
	var def: Dictionary = defs.tree
	var quiet := Rect2(def.quiet[0][0] * 32, def.quiet[0][1] * 32, def.quiet[0][2] * 32, def.quiet[0][3] * 32)
	var w := world(Vector2(def.door[0], def.door[1]) * 32 + Vector2(-20, 0), 299.0)
	if def.has("appears"): w.state[def.appears] = true
	w.state.health = 1000
	Boss.enable(w, defs, true)
	var seen := [0, 0]
	for i in 60 * 40:
		w.now += DT * 1000.0
		Boss.frame(w, DT, null, w.now, Moss.frame)
		check(w.zombies.all(func(z): return z.has("moss") or z.has("boss")), "no human figure")
		for z in w.zombies:
			if z.has("boss"): seen[0] += 1
			else:
				seen[1] += 1
				check(not quiet.has_point(Vector2(z.x, z.y)), "none in the quiet part")
	check(seen[0] > 60 * 39, "the boss stays there: %d" % seen[0])
	check(seen[1] > 100, "and the creatures walk outside of it: %d" % seen[1])
	check(w.get("moss_events", null) is Array, "the events can be read")
	return true


func test_long_walks() -> bool:
	# five random walkers through a night and a morning each: nobody in the water, no lost stand-in, no broken number
	for run in 5:
		seed(700 + run)
		var w := world([CAMP, Vector2(150, 70) * 32, Vector2(20, 40) * 32, Vector2(56, 60) * 32, Vector2(130, 60) * 32][run], 296.0, "axe" if run % 2 else "torch")
		var way := Vector2.RIGHT
		var hold := []
		for i in 60 * 70:
			if i % 45 == 0:
				way = Vector2.from_angle(randf() * TAU) * (1.0 if randf() < 0.8 else 0.0)
				hold = [2] if randf() < 0.4 else ([5] if randf() < 0.1 else [])
			w.now += DT * 1000.0
			Moss.frame(w, DT, pad(hold if i % 45 < 3 else [], way.x, way.y), w.now)
			var list := Moss.creatures(w)
			check(list.size() <= 4, "four at most")
			for m in list:
				check(is_finite(m.x) and is_finite(m.y) and m.melt >= 0.0 and m.melt <= 1.0, "whole numbers")
				check(not w.terrain.water(m.x, m.y), "nobody in the water")
			for z in w.zombies:
				check(z.has("moss") and z.hp == Moss.STAND_IN, "every knock was counted")
			check(w.moss.camp.w.is_empty(), "nothing holds the world between two frames")
		check(w.state.day >= 2, "a new day")
	return true
