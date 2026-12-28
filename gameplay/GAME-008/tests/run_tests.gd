extends SceneTree
## GAME-008 headless tests: the rules (camp.gd), the ground (yard.gd) and the pages (ui/pages.gd, ui/window.gd).
## From gameplay/GAME-008 run:
##   godot --headless --path . --import          (once, for the pictures and class names)
##   godot --headless --path . --script res://tests/run_tests.gd
## Words after "--" run only the tests with one of them in the name: ... run_tests.gd -- test_night
## Exit code 0 when every check passes. A test that stops on a script error counts as failed.
## The playable scene has its own test: tests/run_play.gd.

const Camp := preload("res://camp.gd")
const Kit := preload("res://ui/kit.gd")
const Pages := preload("res://ui/pages.gd")
const Win := preload("res://ui/window.gd")
const Hud := preload("res://ui/hud.gd")
const Yard := preload("res://yard.gd")
const Night := preload("res://night.gd")

const TESTS := [
	"test_data_comes_from_browser_0_6",
	"test_numbers_stand_in_the_source",
	"test_start",
	"test_bag_is_all_or_nothing",
	"test_tools_and_harvest",
	"test_first_pickaxe",
	"test_step_only_when_all_is_there",
	"test_costs_with_the_craft_skill",
	"test_every_recipe_has_an_answer",
	"test_recipes_show_up_when_known",
	"test_goals_to_leinas_carrots",
	"test_raised_bed_matches_browser",
	"test_morning_tells_what_changed",
	"test_things_grow_back",
	"test_lift_move_and_take_apart",
	"test_chest_keeps_things",
	"test_chest_helps_the_bench",
	"test_friends_only_grow",
	"test_wishes_can_be_met_here",
	"test_nups",
	"test_levels_and_skills",
	"test_points_and_slabs_match_browser",
	"test_food_and_night",
	"test_refusals_say_why",
	"test_questions_change_nothing",
	"test_texts",
	"test_pages_can_be_read",
	"test_pages_stay_inside_and_do_not_overlap",
	"test_everything_reachable_by_pad",
	"test_presses_for_the_first_pickaxe",
	"test_refusal_is_shown_in_the_window",
	"test_chest_page",
	"test_way_back_keeps_its_place",
	"test_mouse",
	"test_nothing_is_lost_by_one_press",
	"test_two_languages",
	"test_hud_signs",
	"test_night_numbers_stand_in_the_source",
	"test_night_four_come_from_the_edge",
	"test_night_light_melts_them",
	"test_night_no_flicker_at_the_border",
	"test_night_a_fire_is_a_safe_place",
	"test_night_a_touch_costs_one_heart",
	"test_night_two_hits",
	"test_night_home_protects",
	"test_night_they_wait",
	"test_night_calm",
	"test_night_ends",
	"test_night_tuft_goes_into_the_bag",
	"test_yard_walking_never_sticks",
	"test_yard_everything_can_be_used",
	"test_yard_choice_does_not_flicker",
	"test_yard_ways_for_the_mouse",
	"test_yard_free_ground_is_one_piece",
	"test_yard_building",
	"test_yard_preview_starts_on_free_ground",
	"test_yard_mined_boulder",
	"test_yard_only_pebbles_lie_at_a_foot",
	"test_yard_stepping_aside",
	"test_manifest_names_every_file",
]


class Errors extends Logger:
	var errors := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _edit: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type != Logger.ERROR_TYPE_WARNING: errors += 1


var _errors := Errors.new()
var _checks := 0
var _failures := 0
var _current := ""


func _initialize() -> void:
	OS.add_logger(_errors)
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	var only := OS.get_cmdline_user_args()      # words after "--": only the tests with one of them in the name
	var list := TESTS.filter(func(q): return only.is_empty() or Array(only).any(func(w): return w in q))
	for t in list:
		_current = t
		var before := _failures
		var logged := _errors.errors
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		check(_errors.errors == logged, "no error was logged (%d)" % (_errors.errors - logged))
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-008: %d tests, %d checks, %d failed" % [list.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		print("  not ok in %s: %s" % [_current, what])


func same(a, b, what: String) -> void:
	check(str(a) == str(b), "%s: got %s, wanted %s" % [what, a, b])


func camp(items := {}) -> RefCounted:
	var c = Camp.new()
	for k in items: c.add(k, items[k])
	return c


func window(c, places := ["bench"], pad := true) -> Control:
	var w = Win.new()
	w.c = c
	w.ui.pad = pad
	w.ui.places = places
	w.size = Vector2(1920, 1080)
	return w


# ---------------------------------------------------------------- data
func _source(path: String) -> String:
	return ProjectSettings.globalize_path("res://").path_join("../../" + path)


func test_data_comes_from_browser_0_6() -> bool:
	var c = camp()
	for f in c.data.sources:
		var p := _source(f)
		if not FileAccess.file_exists(p):
			print("  note: %s is not beside this project, so its hash was not compared" % f)
			continue
		same(FileAccess.get_sha256(p), c.data.sources[f], f + " unchanged since the export")
	same(c.data.recipes.size(), 48, "recipes")
	same(c.data.items.size(), 37, "items")
	same(c.data.skills.size(), 13, "skills")
	return true


func test_numbers_stand_in_the_source() -> bool:
	# Numbers that live inside functions of game.js were copied by hand. This reads the lines they came from.
	var p := _source("src/game.js")
	if not FileAccess.file_exists(p):
		print("  note: src/ is not beside this project, so no number was compared with the browser's source")
		return true
	var t := FileAccess.get_file_as_string(p)
	for a in ["const n=(r.type==='wood'?5:r.type==='stone'?4:3)+(state.skills.gather||0)", "r.type==='wood'?1080:360", "['berries','herbs','cactus'].includes(r.type)?3:1+(state.skills.gather||0)",
			"state.time>55||state.day>1", "addOrDrop('star',6);gainXP(state,35)", "state.worldAge+=360-state.time;state.day++;state.time=0;",
			"if(craftItem(state,r,cost)){gainXP(state,8)", "}gainXP(state,5);burst(loc.cx,loc.cy", "if(wasNight&&state.time<300){zombies.length=0;state.nightsSurvived=(state.nightsSurvived||0)+1;gainXP(state,20)"]:
		check(t.contains(a), "game.js has: " + a)
	var m := FileAccess.get_file_as_string(_source("src/model.js"))
	for a in ["(s.worldAge-bed.planted)/crops[bed.crop].duration", "s.harvested++;gainXP(s,10)", "s.npcQuests[npc.id]=true;gainXP(s,35)", "while(s.xp>=s.level*35){s.xp-=s.level*35;s.level++;s.points++;}",
			"(recipe.quantity||1)*(recipe.id==='slab'&&s.skills.mason?2:1)"]:
		check(m.contains(a), "model.js has: " + a)
	return true


func test_start() -> bool:
	var c = camp()
	same(c.s.tools, ["hand", "axe"], "tools at the start")
	same(c.s.slots, 20, "bag")
	same(c.max_health(), 5, "hearts")
	same(c.goal_id(), "pickaxe", "first goal")
	same(c.used(), 0, "empty bag")
	return true


func test_bag_is_all_or_nothing() -> bool:
	var c = camp({"wood": 25})
	same(c.used(), 2, "25 wood is two stacks of at most 20")
	same(c.stacks().map(func(e): return e.n), [20, 5], "stacks")
	c.s.slots = 2
	check(c.add("wood", 15), "15 more still fit into the second stack")
	check(not c.add("wood", 1), "the 41st does not fit")
	same(c.have("wood"), 40, "nothing was added by the refusal")
	check(not c.add("stone", 1), "no free slot for a new thing")
	return true


# ---------------------------------------------------------------- gathering and making
func test_tools_and_harvest() -> bool:
	var c = camp()
	same(c.can_work("tree"), "", "the axe comes into the hand by itself")
	check(c.take_tool("tree"), "the tool was changed")
	same(c.tool_id(), "axe", "axe in hand")
	c.options.auto_tool = false
	c.s.tool = 0
	same(c.can_work("tree"), "need_axe", "without the help the player chooses, as in 0.6")
	c.options.auto_tool = true
	same(c.can_work("boulder"), "need_pickaxe", "no pickaxe yet")
	for e in [["branch", "wood", 1], ["pebble", "stone", 1], ["herb", "herbs", 3], ["bush", "berries", 3], ["tree", "wood", 5], ["boulder", "stone", 4]]:
		var d = camp()
		var r: Dictionary = d.harvest(e[0])
		same([r.id, r.n], [e[1], e[2]], e[0])
	var g = camp()
	g.s.skills = {"gather": 2, "logger": 1}
	same(g.harvest("tree").n, 9, "5 wood, 2 for gathering, 2 for the logger")
	same(g.harvest("branch").n, 1, "a branch stays one piece")
	same(g.power("tree"), 3, "hits get stronger")
	return true


func test_first_pickaxe() -> bool:
	var c = camp({"wood": 3, "stone": 3, "herbs": 1})
	var st: Dictionary = c.status("pickaxe", ["bench"])
	same([st.act, st.get("step", "")], ["step", "fiber"], "fibre first, offered by the same button")
	var a: Dictionary = c.make("pickaxe", ["bench"])
	same([a.id, a.n], ["fiber", 3], "one herb gives three fibres")
	same(c.status("pickaxe", ["bench"]).act, "make", "now the pickaxe")
	check(c.make("pickaxe", ["bench"]).ok, "made")
	check(c.s.tools.has("pickaxe"), "in the hotbar")
	same([c.have("wood"), c.have("stone"), c.have("herbs"), c.have("fiber")], [0, 0, 0, 2], "paid exactly")
	same(c.status("pickaxe", ["bench"]).why, "have", "it says that it is there")
	return true


func test_step_only_when_all_is_there() -> bool:
	var c = camp({"wood": 2, "stone": 3, "herbs": 1})
	same(c.status("pickaxe", ["bench"]).act, "none", "wood is missing, so no half steps")
	c.add("wood", 1)
	same(c.status("pickaxe", []).act, "step", "fibre can be made anywhere by hand")
	c.make("pickaxe", [])
	same(c.status("pickaxe", []).why, "bench", "the pickaxe itself needs the bench")
	same(c.make("pickaxe", []).ok, false, "and is not made elsewhere")
	return true


func test_costs_with_the_craft_skill() -> bool:
	var c = camp()
	same(c.cost("fire"), {"wood": 5, "stone": 4}, "fire")
	c.s.skills["craft"] = 3
	same(c.cost("fire"), {"wood": 4, "stone": 3}, "a tenth less per rank, rounded up")
	return true


func test_every_recipe_has_an_answer() -> bool:
	# No recipe may leave the big button without a word or a picture
	var c = camp()
	for places in [[], ["bench"], ["bench", "fire", "furnace", "water"]]:
		for id in c.by_id:
			var st: Dictionary = c.status(id, places)
			check(st.act in ["make", "build", "step"] or c.words.has("b_" + st.why), "%s at %s has a reason with words" % [id, places])
			if st.why == "missing": check(st.lack.size() > 0 and c.words.has("s_" + st.lack[0].pic), "%s: a word on where to find %s" % [id, st.lack[0].pic])
	return true


func test_recipes_show_up_when_known() -> bool:
	var c = camp()
	check(c.known("pickaxe"), "the goal is always shown")
	check(not c.known("frostLamp"), "a recipe with unknown materials waits")
	var n: int = c.hidden_count()
	c.add("wood", 1)
	c.add("stone", 1)
	check(c.hidden_count() < n, "finding things shows more recipes")
	c.options.discover = false
	same(c.hidden_count(), 0, "the help can be switched off")
	return true


func test_goals_to_leinas_carrots() -> bool:
	var c = camp()
	var seen := []
	var all := func():
		if seen.is_empty() or seen[-1] != c.goal_id(): seen.append(c.goal_id())
	all.call()
	same(c.wanted(), {"wood": true, "stone": true, "herbs": true}, "materials for the pickaxe glow")
	for e in [["wood", 3], ["stone", 3], ["herbs", 1]]: c.add(e[0], e[1])
	same(c.wanted(), {"bench": true}, "then the bench")
	c.make("pickaxe", ["bench"])
	c.make("pickaxe", ["bench"])
	all.call()
	for e in [["wood", 20], ["stone", 9]]: c.add(e[0], e[1])
	check(c.place("fire", Vector2.ZERO).ok, "fire")
	all.call()
	same(c.wanted(), {"tent": true}, "the tent glows for resting")
	c.rest()
	all.call()
	check(c.make("torch", ["bench"]).ok, "torch")
	all.call()
	check(c.place("garden", Vector2(1, 1)).ok, "bed")
	all.call()
	same([c.goal().step, c.wanted()], ["plant", {"garden": true}], "plant")
	check(c.plant(c.beds()[0], "carrot"), "planted")
	same([c.goal().step, c.wanted()], ["grow", {"tent": true}], "wait or sleep")
	c.rest()
	same([c.goal().step, c.wanted()], ["pick", {"garden": true}], "ripe in the morning")
	check(c.harvest_bed(c.beds()[0]).ok, "harvest")
	same([c.goal().step, c.wanted()], ["bring", {"leina": true}], "to Leina")
	c.greet("ranger")
	same(c.grant("ranger").reward, {"herbs": 4.0, "wood": 8.0}, "the thanks of Leina from 0.6")
	all.call()
	same(seen, ["pickaxe", "fire", "rest", "torch", "garden", "leina", ""], "the way through the prototype")
	return true


# ---------------------------------------------------------------- bed, morning, world
func _with_bed() -> RefCounted:
	var c = camp({"wood": 4, "stone": 1})
	c.place("garden", Vector2(0, 0))
	return c


func test_raised_bed_matches_browser() -> bool:
	for crop in camp().data.crops:
		var c = _with_bed()
		check(c.plant(0, crop), "plant " + crop)
		check(not c.plant(0, "carrot"), "a full bed takes no second plant")
		var want := {"carrot": [180, 3], "potato": [240, 4], "berries": [210, 3], "herbs": [180, 3], "magicFlower": [300, 2]}[crop] as Array
		c.advance(want[0] - 1.0)
		check(c.progress(0) < 1.0 and not c.harvest_bed(0).ok, crop + " is not ripe one second early")
		c.advance(1.0)
		var xp: int = c.s.xp
		var r: Dictionary = c.harvest_bed(0)
		same([r.ok, r.id, r.n], [true, crop, want[1]], "harvest")
		check(c.s.xp == xp + 10 or r.level_up, "10 points")
		same(c.progress(0), 0.0, "the bed is empty again")
	return true


func test_morning_tells_what_changed() -> bool:
	var c = _with_bed()
	c.add("herbs", 2)
	c.plant(0, "carrot")
	c.greet("ranger")
	c.rest()
	c.greet("ranger")
	same(c.wish("ranger").kind, "small", "a small wish on the second day")
	check(c.grant("ranger").ok, "helped Leina")
	c.s.placed[0].planted = c.s.age - 1.0
	var r: Dictionary = c.rest()
	same(r.day, 3, "third day")
	same(r.news.map(func(n): return n.kind), ["ripe", "gift"], "ripe carrots and a gift")
	same([r.news[1].who, r.news[1].pic, r.news[1].n], ["ranger", "berries", 3], "three berries from Leina")
	same(c.rest().news, [], "a quiet night has no news, and the gift does not repeat")
	return true


func test_things_grow_back() -> bool:
	var c = camp()
	check(c.take("oak_0", "tree").ok and c.take("herb_0", "herb").ok, "taken")
	check(not c.is_there("oak_0") and not c.is_there("herb_0"), "gone")
	same(c.take("herb_0", "herb").why, "gone", "not twice")
	same(c.rest().news.map(func(n): return n.kind), ["back"], "the herb is back in the morning")
	check(c.is_there("herb_0") and not c.is_there("oak_0"), "the tree needs three days")
	c.rest()
	c.rest()
	check(c.is_there("oak_0"), "the tree is back")
	var f = camp()
	f.s.slots = 1
	f.add("stone", 1)
	same(f.take("oak_1", "tree").why, "full", "a full bag")
	check(f.is_there("oak_1"), "leaves the tree standing")
	return true


func test_lift_move_and_take_apart() -> bool:
	var c = camp({"wood": 9, "stone": 5})
	c.place("fire", Vector2(1, 0))
	c.place("garden", Vector2(2, 0))
	same([c.have("wood"), c.have("stone")], [0, 0], "paid")
	check(c.lift(0), "lifted")
	check(not c.lift(0), "one thing in the hands")
	check(c.put_down(Vector2(3, 3), 1), "put down elsewhere")
	same([c.s.placed[1].id, c.s.placed[1].at, c.s.placed[1].turn], ["fire", Vector2(3, 3), 1], "moved without cost")
	check(c.lift(1), "lifted again")
	same(c.take_apart().back, {"wood": 5, "stone": 4}, "all materials come back")
	same([c.have("wood"), c.have("stone"), c.s.placed.size()], [5, 4, 1], "in the bag")
	c.plant(0, "carrot")
	same(c.can_lift(0), "still_growing", "a bed with a plant stays")
	check(not c.lift(0), "so nothing is destroyed by accident")
	var f = camp({"wood": 5, "stone": 4})
	f.place("fire", Vector2.ZERO)
	f.s.slots = 1
	f.lift(0)
	same(f.take_apart().why, "full", "no room for wood and stone")
	same([f.have("wood"), f.s.carry.id], [0, "fire"], "nothing half done")
	check(f.put_back(), "back to its place")
	same(f.s.placed[0].at, Vector2.ZERO, "where it stood")
	var g = camp({"wood": 4, "stone": 1})
	g.s.done = {"fire": true, "rest": true}
	g.s.tools.append_array(["pickaxe", "torch"])
	g.place("garden", Vector2.ZERO)
	same(g.goal_id(), "leina", "bed built")
	g.lift(0)
	same(g.goal_id(), "leina", "carrying it changes no goal")
	g.take_apart()
	same(g.goal_id(), "garden", "a bed is needed again")
	return true


func _with_chest(items := {}, inside := {}) -> RefCounted:
	var c = camp({"wood": 6, "fiber": 2})
	c.place("chest", Vector2(1, 0))
	for k in inside: c.s.placed[0].items[k] = inside[k]
	for k in items: c.add(k, items[k])
	return c


func test_chest_keeps_things() -> bool:
	var c = _with_chest({"wood": 34, "stone": 3})
	same([c.in_bag("wood"), c.chest_stacks(0)], [34, []], "a new chest is empty")
	same(c.store(0, "wood", 20), 20, "a stack goes in")
	same([c.in_bag("wood"), c.s.placed[0].items, c.have("wood")], [14, {"wood": 20}, 34], "and is still there to be used")
	same(c.store(0, "wood", 20), 14, "never more than there is")
	same(c.s.bag, {"stone": 3}, "the bag is lighter")
	same(c.fetch(0, "wood", 20), 20, "a stack comes out")
	same([c.in_bag("wood"), c.s.placed[0].items], [20, {"wood": 14}], "the rest stays")
	c.add("stone", 2)
	same(c.store_same(0), 20, "only what the chest already has")
	same([c.s.bag, c.s.placed[0].items], [{"stone": 5}, {"wood": 34}], "the stone stays in the bag")
	# the limits of both sides
	var f = _with_chest({"stone": 30}, {"wood": 19 * 20, "stone": 15})
	same(f.store(0, "stone", 20), 5, "a full chest takes only what fits")
	same(f.store(0, "stone", 20), 0, "and then nothing")
	same([f.in_bag("stone"), f.s.placed[0].items.stone], [25, 20], "nothing is lost")
	f.s.slots = 2
	same(f.fetch(0, "wood", 20), 0, "a full bag takes nothing out")
	same(f.fetch(0, "stone", 20), 15, "but fills its own stack")
	same(f.in_bag("stone") + f.s.placed[0].items.stone, 45, "nothing is lost either")
	# lifting, moving and taking apart
	var m = _with_chest({}, {"berries": 4, "wood": 3})
	m.lift(0)
	m.put_down(Vector2(3, 3), 2)
	same(m.s.placed[0].items, {"berries": 4, "wood": 3}, "a moved chest keeps its things")
	m.lift(0)
	m.s.slots = 2
	same(m.take_apart(), {"ok": false, "why": "full"}, "no room for all of it")
	same([m.s.bag, m.s.carry.items], [{}, {"berries": 4, "wood": 3}], "nothing half done")
	m.s.slots = 3
	same(m.take_apart().back, {"wood": 9, "fiber": 2, "berries": 4}, "material and contents come back")
	same(m.s.bag, {"wood": 9, "fiber": 2, "berries": 4}, "all of it")
	same(_with_chest({}, {"berries": 2}).eat().why, "no_food", "food is eaten from the bag")
	return true


func test_chest_helps_the_bench() -> bool:
	# model.js:129 to 142: the bag is used first, then the chests
	var c = _with_chest({"wood": 1, "stone": 3, "fiber": 1}, {"wood": 9})
	same(c.need("pickaxe").map(func(n): return n.have), [10, 3, 1], "the bench counts both")
	check(c.make("pickaxe", ["bench"]).ok, "made")
	same([c.s.bag, c.s.placed[0].items], [{}, {"wood": 7}], "one wood from the bag, two from the chest")
	var s = _with_chest({"wood": 2}, {"herbs": 1})
	var r: Dictionary = s.make("torch", ["bench"])
	same([r.ok, r.id, s.in_bag("fiber")], [true, "fiber", 3], "the missing part is made from what lies in the chest")
	var b = _with_chest({"stone": 4}, {"wood": 5})
	check(b.place("fire", Vector2(2, 2)).ok, "building uses it too")
	same([b.s.bag, b.s.placed[0].items], [{}, {}], "paid from both")
	var g = _with_chest({}, {"carrot": 3})
	check(g.can_give("ranger"), "Leina's carrots may lie in the chest")
	check(g.give("ranger").ok, "given")
	same(g.s.placed[0].items, {}, "taken from the chest")
	# an exchange that fails half way leaves both sides as they were
	var h = _with_chest({"stone": 1}, {"carrot": 4})
	h.s.slots = 1
	same(h.give("ranger").why, "full", "no room for the thanks")
	same([h.s.bag, h.s.placed[0].items], [{"stone": 1}, {"carrot": 4}], "nothing half done")
	return true


# ---------------------------------------------------------------- friends and Nups
func test_friends_only_grow() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 8
	for run in 40:
		var c = camp()
		var before := {"ranger": 0.0, "miner": 0.0}
		for i in 60:
			var id: String = ["ranger", "miner"][rng.randi() % 2]
			match rng.randi() % 5:
				0: c.greet(id)
				1:
					if rng.randf() < 0.5: c.add(["wood", "stone", "herbs", "berries", "carrot"][rng.randi() % 5], 3)
				2: c.grant(id)
				3: c.rest()
				4: c.advance(rng.randf() * 100.0)
			for k in before:
				var now: float = c.friend(k).petals
				check(now >= before[k] and now <= 5.0, "petals never fall and stop at five")
				before[k] = now
	var d = camp()
	d.greet("ranger")
	var p: float = d.friend("ranger").petals
	for i in 30: d.rest()
	same(d.friend("ranger").petals, p, "staying away for thirty days costs nothing")
	check(d.greet("ranger").first, "and Leina is glad to see Simm")
	check(not d.greet("ranger").first, "a second hello on the same day counts once")
	return true


func test_wishes_can_be_met_here() -> bool:
	var c = camp()
	for id in ["ranger", "miner"]:
		check(c.friends[id].lines.size() >= 5 and c.friends[id].wishes.size() >= 3, id + " has something new to say")
		for w in c.friends[id].wishes:
			var a := 0
			var b := 0
			for k in w.need:
				check(k in ["wood", "stone", "herbs", "berries"], "%s can be found in the clearing" % k)
				a += int(w.need[k])
			for k in w.give: b += int(w.give[k])
			check(b > a, "the thanks are larger than the wish")
	c.greet("miner")
	same(c.wish("miner").kind, "big", "the first day asks for what 0.6 asks for")
	same(c.line("miner"), "", "with the line of 0.6")
	c.rest()
	c.greet("miner")
	check(c.line("miner") != "", "a new line on the second day")
	c.add("iron", 2)
	same(c.wish("miner").kind, "big", "what can be handed over now comes first")
	check(c.grant("miner").ok, "given")
	same(c.wish("miner").kind, "small", "today's small wish is still open")
	c.add("stone", 3)
	check(c.grant("miner").ok, "given")
	check(c.wish("miner").is_empty(), "nothing more today")
	return true


func test_nups() -> bool:
	var c = camp()
	c.advance(55.0)
	check(not c.nups_comes(), "not at 55 seconds")
	c.advance(0.1)
	check(c.nups_comes(), "right after")
	check(not c.nups_comes(), "only once")
	same(c.pet(), 0, "petting needs a friend")
	var r: Dictionary = c.greet_nups()
	same([r.id, r.n], ["star", 6], "six star metal, as in 0.6")
	check(not c.greet_nups().ok, "only once")
	for i in 20: c.pet()
	same(c.s.nups.pets, 20, "as often as a child likes")
	var d = camp()
	d.rest()
	check(d.nups_comes(), "or on the second morning")
	return true


func test_levels_and_skills() -> bool:
	var c = camp()
	check(not c.gain(34) and c.gain(1), "level two at 35 points")
	same([c.s.level, c.s.xp, c.s.points], [2, 0, 1], "one star to spend")
	same(c.can_learn("logger"), "learn_first", "gathering first")
	check(c.learn("gather"), "learned")
	same(c.can_learn("logger"), "need_point", "no star left")
	c.s.points = 1
	check(c.learn("combat"), "learned")
	same([c.max_health(), c.s.health], [6, 6.0], "one heart more, and it is full")
	return true


func test_points_and_slabs_match_browser() -> bool:
	# 8 points for making (game.js:269), 5 for building (454), 20 for a night that was lived through awake (508), none for sleeping (808)
	var c = camp({"wood": 9, "stone": 5, "herbs": 1})
	c.make("fiber", [])
	same(c.s.xp, 8, "making")
	check(c.place("fire", Vector2.ZERO).ok, "a fire")
	same(c.s.xp, 13, "building")
	check(c.lift(0) and c.put_down(Vector2(1, 0), 0), "moved")
	same(c.s.xp, 13, "moving gives nothing")
	c.s.time = 359.0
	check(not c.advance(0.5), "the night is not over yet")
	same([c.s.day, c.s.xp], [1, 13], "so nothing changes")
	check(not c.advance(1.0), "dawn, and the level is not full")
	same([c.s.day, c.s.xp, c.s.level], [2, 33, 1], "dawn for somebody who is awake")
	c.s.time = 359.5
	check(c.advance(1.0), "the next dawn fills it")
	same([c.s.day, c.s.xp, c.s.level, c.s.points], [3, 18, 2, 1], "level two and a star")
	c.rest()
	same([c.s.day, c.s.xp], [4, 18], "sleeping gives rest, not points")
	# the skill mason gives two slabs for the same stone (model.js:85 and 140)
	var d = camp({"stone": 4})
	same([d.make("slab", ["furnace"]).n, d.have("slab"), d.have("stone")], [1, 1, 2], "one slab without the skill")
	d.s.skills = {"craft": 1, "mason": 1}
	same([d.make("slab", ["furnace"]).n, d.have("slab"), d.have("stone")], [2, 3, 0], "two with it")
	same(d.quantity("fiber"), 3, "nothing else gets more")
	var w = window(d, ["furnace"])
	w.ui.sel = "slab"
	w.open_bag("slab")
	w._focus("recipe:slab")
	check(w.list.any(func(e): return e.k == "text" and e.t == c.recipe_name("slab") + " \u00d72"), "the page shows the two")
	w.free()
	return true


func test_food_and_night() -> bool:
	var c = camp({"berries": 2, "bakedPotato": 1})
	c.s.food = 50.0
	same(c.food_in_bag(), "bakedPotato", "order of 0.6")
	check(c.eat().ok, "eaten")
	same(c.s.food, 85.0, "35 more")
	c.s.food = 100.0
	same(c.eat().why, "not_hungry", "a full stomach keeps the food")
	same(c.have("berries"), 2, "berries kept")
	c.s.time = 260.0
	same(c.sky().sky, "dusk", "a sinking sun before the night")
	c.s.time = 300.0
	same(c.sky().sky, "night", "night from 300 seconds")
	c.s.food = 3.0
	c.rest()
	same([c.s.food, c.s.time, c.sky().sky], [25.0, 0.0, "day"], "the morning helps a hungry player")
	return true


func test_refusals_say_why() -> bool:
	# Every action that is refused answers {ok: false, why} and nothing else, and leaves the whole state as it was
	var full := func(items := {}) -> RefCounted:
		var f = camp(items)
		f.s.slots = f.used()
		return f
	var apart = camp({"wood": 5, "stone": 4})
	apart.place("fire", Vector2.ZERO)
	apart.lift(0)
	apart.s.slots = 1
	var bed = _with_bed()
	bed.plant(0, "carrot")
	var ripe = _with_bed()
	ripe.plant(0, "carrot")
	ripe.advance(200.0)
	ripe.add("stone", 1)
	ripe.s.slots = 1
	var picked = camp()
	picked.take("herb_0", "herb")
	var helped = camp({"carrot": 6})
	helped.give("ranger")
	var alone = camp()
	alone.greet("ranger")
	alone.s.helped["ranger"] = true
	var small = camp()
	small.greet("ranger")
	small.rest()
	small.greet("ranger")
	for k in small.wish("ranger").need: small.add(k, int(small.wish("ranger").need[k]) + 1)
	small.s.slots = small.used()
	var nups = camp()
	nups.s.nups.come = true
	nups.greet_nups()
	var guest = full.call({"wood": 1})
	guest.s.nups.come = true
	var owner_ = camp()
	owner_.s.tools.append("pickaxe")
	var well = camp({"berries": 1})
	for e in [
			["make: no material", camp(), func(c): return c.make("torch", ["bench"]), "missing"],
			["make: away from the bench", camp({"wood": 9, "fiber": 9}), func(c): return c.make("torch", []), "bench"],
			["make: no fire", camp({"meat": 1}), func(c): return c.make("roast", ["bench"]), "fire"],
			["make: it is there", owner_, func(c): return c.make("pickaxe", ["bench"]), "have"],
			["make: the simple tool comes first", camp(), func(c): return c.make("copperPickaxe", ["bench"]), "basic"],
			["make: a thing that is built", camp({"wood": 9, "stone": 9}), func(c): return c.make("fire", ["bench"]), "build"],
			["make: full bag", full.call({"stone": 5}), func(c): return c.make("slab", ["furnace"]), "full"],
			["place: a thing that is made", camp({"wood": 9, "fiber": 9}), func(c): return c.place("torch", Vector2.ZERO), "make"],
			["place: no material", camp(), func(c): return c.place("fire", Vector2.ZERO), "missing"],
			["place: a part has to be made first", camp({"wood": 6, "herbs": 1}), func(c): return c.place("chest", Vector2.ZERO), "missing"],
			["take apart: nothing is lifted", camp(), func(c): return c.take_apart(), "nothing"],
			["take apart: full bag", apart, func(c): return c.take_apart(), "full"],
			["eat: nothing to eat", camp(), func(c): return c.eat(), "no_food"],
			["eat: that is no food", camp({"wood": 1}), func(c): return c.eat("wood"), "no_food"],
			["eat: not hungry", well, func(c): return c.eat(), "not_hungry"],
			["take: it is gone", picked, func(c): return c.take("herb_0", "herb"), "gone"],
			["take: full bag", full.call({"stone": 1}), func(c): return c.take("herb_0", "herb"), "full"],
			["harvest: it still grows", bed, func(c): return c.harvest_bed(0), "growing"],
			["harvest: an empty bed", _with_bed(), func(c): return c.harvest_bed(0), "growing"],
			["harvest: full bag", ripe, func(c): return c.harvest_bed(0), "full"],
			["give: no carrots", camp(), func(c): return c.give("ranger"), "missing"],
			["give: done already", helped, func(c): return c.give("ranger"), "given"],
			["give: full bag", full.call({"carrot": 4, "stone": 1}), func(c): return c.give("ranger"), "full"],
			["give: one of two thanks would fit", full.call({"carrot": 3, "stone": 1}), func(c): return c.give("ranger"), "full"],
			["grant: no carrots", camp(), func(c): return c.grant("ranger"), "missing"],
			["grant: no wish is open", alone, func(c): return c.grant("ranger"), "nothing"],
			["grant: full bag", small, func(c): return c.grant("ranger"), "full"],
			["greet Nups: not here yet", camp(), func(c): return c.greet_nups(), "gone"],
			["greet Nups: friends already", nups, func(c): return c.greet_nups(), "given"],
			["greet Nups: full bag", guest, func(c): return c.greet_nups(), "full"]]:
		var before := str(e[1].s)
		same(e[2].call(e[1]), {"ok": false, "why": e[3]}, e[0])
		same(str(e[1].s), before, e[0] + ", nothing changed")
	return true


func test_questions_change_nothing() -> bool:
	# A page or a sign may ask as often as it likes: a new adventure, a day with small wishes, and a camp with a bed and a chest
	var first = camp()
	var later = _with_chest({"wood": 2, "stone": 30, "herbs": 2}, {"wood": 9, "carrot": 1})
	for id in ["pickaxe", "torch"]: later.s.tools.append(id)
	for id in ["fire", "rest"]: later.s.done[id] = true
	later.s.helped["ranger"] = true
	later.add("wood", 2)
	later.s.placed.append({"id": "garden", "at": Vector2(2, 0), "turn": 0, "day": 1, "paid": {"wood": 4, "stone": 1}, "crop": "carrot", "planted": 0.0})
	later.rest()
	var full = camp({"stone": 60})
	full.s.slots = 3
	var asked := 0
	for c in [first, later, full]:
		var before := str(c.s)
		for places in [[], ["bench"], ["bench", "fire", "furnace", "water"]]:
			for id in c.by_id:
				c.status(id, places)
				asked += 1
			for f in ["now", "tools", "food", "home", "light", "all"]: c.book(f, places)
		for id in c.by_id:
			c.need(id)
			c.missing(id)
			c.raw_need(id)
			c.known(id)
			c.owned(id)
			c.quantity(id)
		for id in c.data.items:
			c.have(id)
			c.fits(id, 7)
			c.used_for(id)
		for id in ["ranger", "miner"]:
			c.friend(id)
			c.wish(id)
			c.line(id)
			c.can_give(id)
			c.can_grant(id)
		for k in c.data.skills: c.can_learn(k.id)
		for i in c.s.placed.size():
			c.can_lift(i)
			c.progress(i)
			c.chest_stacks(i)
		c.used()
		c.stacks()
		c.goal()
		c.wanted()
		c.sky()
		c.food_in_bag()
		c.hidden_count()
		same(str(c.s), before, "nothing changed")
	check(asked > 100, "asked %d times" % asked)
	same(later.goal().id, "talk", "the second adventure is the one in which the goal is a person")
	same(first.friend("miner"), {"petals": 0.0, "met": 0, "day": 0, "wish": 0, "helped": 0}, "a person whom Simm has not met")
	check(first.s.friends.is_empty(), "is not stored")
	first.greet("miner")
	same([first.s.friends.keys(), first.friend("miner").met], [["miner"], 1], "a greeting is")
	return true


func test_texts() -> bool:
	var c = camp()
	var all := {}
	for k in c.words: all[k] = c.words[k]
	for id in ["ranger", "miner"]:
		for i in c.friends[id].lines.size(): all["%s_line_%d" % [id, i]] = c.friends[id].lines[i]
		for i in c.friends[id].wishes.size(): all["%s_wish_%d" % [id, i]] = c.friends[id].wishes[i].text
	for k in all:
		for l in ["et", "en"]:
			var t: String = all[k].get(l, "")
			check(t != "", "%s has %s" % [k, l])
			check(not t.contains("\u2014") and not t.contains("\u2013"), "%s has no long dash" % k)
			check(t.split(" ").size() <= 11, "%s is short: %s" % [k, t])
			check(t != t.to_upper() or t.length() < 4, "%s is not in capitals" % k)
	return true


# ---------------------------------------------------------------- pages
const STATES := {
	"start": {},
	"some": {"wood": 2, "stone": 3, "herbs": 1},
	"rich": {"wood": 34, "stone": 19, "herbs": 5, "berries": 6, "fiber": 3, "carrot": 3, "iron": 2, "copper": 4, "crystal": 1, "meat": 3, "water": 2, "potato": 2, "glass": 2, "sand": 7, "fur": 1, "bakedPotato": 1},
}
const ALL := ["bag", "goals", "skills", "map", "pause", "settings", "help", "new", "plant", "title", "card", "chest"]
const INSIDE := {"start": {}, "some": {"stone": 7}, "rich": {"wood": 61, "berries": 20, "magicFlower": 3, "frostShard": 11, "trollMoss": 2, "copperOre": 14, "healPotion": 1}}


func _chest_for(c, w, state: String) -> void:
	c.s.placed.append({"id": "chest", "at": Vector2.ZERO, "turn": 0, "day": 1, "paid": {"wood": 6, "fiber": 2}, "items": (INSIDE[state] as Dictionary).duplicate()})
	w.ui.chest = 0


func _pages(run: Callable) -> void:
	# every page, three bags, both languages, pad and keys, every filter and every focus on the bag page
	for l in ["et", "en"]:
		for state in STATES:
			for pad in [true, false]:
				var c = camp(STATES[state])
				c.lang = l
				c.s.points = 2
				if state == "rich":
					c.s.slots = 40
					c.s.tools.append_array(["pickaxe", "torch"])
					c.s.food = 40.0
					c._friend("ranger").petals = 2.5
				var w = window(c, ["bench", "fire"], pad)
				w.ui.card = {"sign": "sun", "title": c.say("c_morning"), "sub": c.say("day", "3"), "stop": true, "tiles": [{"pic": "carrot", "sign": "news"}, {"pic": "berries", "n": 3, "face": "face_leina"}, {"pic": "leaf", "sign": "sprout"}, {"pic": "garden", "sign": "tick"}, {"pic": "torch", "sign": "tick"}, {"pic": "fire", "sign": "tick"}, {"pic": "chest", "sign": "tick"}]}
				w.ui.saved = state == "rich"
				_chest_for(c, w, state)
				for p in ALL:
					w.show_page(p)
					run.call(w, "%s %s %s" % [p, l, state])
					if p == "chest":
						for a in w.areas():
							w._focus(a.id)
							run.call(w, "%s %s %s %s" % [p, l, state, a.id])
						for full in ["b_full", "b_chest_full"]:
							w.ui.say = {"text": c.say(full), "pic": "chest", "good": false}
							w.rebuild()
							run.call(w, "%s %s %s" % [p, l, full])
					if p == "bag":
						for f in Pages.FILTERS:
							w._filter(f[0])
							for a in w.areas():
								w._focus(a.id)
								run.call(w, "%s %s %s %s" % [p, l, state, a.id])
					if p == "skills":
						for a in w.areas():
							w._focus(a.id)
							run.call(w, "%s %s %s" % [p, l, a.id])
				w.free()


func test_pages_can_be_read() -> bool:
	# 31 units are 26 px at 1920 x 1080, the smallest text the Xbox guideline 101 names for a console, letters on buttons included.
	# 4.5 to 1 is the contrast it names for text (102). Both are checked for every word on every page.
	# `all` counts like fixtures/ux_route.cjs does in browser 0.6: words, numbers and the letters on the buttons.
	var worst := {"size": 999.0, "contrast": 99.0, "words": 0, "page": "", "all": 0, "all_page": ""}
	var rule := RegEx.create_from_string("[\\p{L}\\p{N}][\\p{L}\\p{N}%/.:-]*")
	var bad := {}
	_pages(func(w, name):
		var words := 0
		var all := 0
		for e in w.list:
			var t: String = Kit.letters(e.g, w.ui.pad) if e.k == "glyph" else str(e.get("t", ""))
			all += rule.search_all(t).size()
			if e.k == "glyph" and t != "":
				worst.size = minf(worst.size, e.h * Kit.LETTER)
				if e.h * Kit.LETTER < Pages.SMALL - 0.01: bad["the letters on %s are %.1f units" % [t, e.h * Kit.LETTER]] = name
			elif e.k == "text":
				worst.size = minf(worst.size, e.s)
				if e.s < Pages.SMALL - 0.01: bad["'%s' is %.1f units" % [e.t, e.s]] = name
				if Kit.width(e.t, e.s, e.w) > e.room + 1.0: bad["'%s' needs %.0f and has %.0f units" % [e.t, Kit.width(e.t, e.s, e.w), e.room]] = name
				var bg: Color = Color("16231b").blend(e.bg)
				var k := Kit.contrast(Color("16231b").blend(e.c), bg)
				worst.contrast = minf(worst.contrast, k)
				if k < 4.5: bad["'%s' has a contrast of %.1f" % [e.t, k]] = name
				words += (e.t as String).split(" ", false).size()
			elif e.k == "count":
				worst.size = minf(worst.size, e.s)
				if e.s < Pages.SMALL: bad["count %s is %.1f units" % [e.t, e.s]] = name
		if words > worst.words:
			worst.words = words
			worst.page = name
		if all > worst.all:
			worst.all = all
			worst.all_page = name)
	for b in bad: check(false, b + " (first on %s)" % bad[b])
	check(bad.is_empty(), "all text is large and clear enough")
	print("  smallest text %.1f units (%.1f px at 1080p), lowest contrast %.1f, most words on one page %d (%s), counted like the browser route %d (%s)" % [worst.size, worst.size * 0.8504, worst.contrast, worst.words, worst.page, worst.all, worst.all_page])
	check(worst.words <= 45, "no page has more than 45 words")
	return true


func test_pages_stay_inside_and_do_not_overlap() -> bool:
	# What the focus can stand on and what only the mouse can press, such as the line at the lower edge. 91.8 units are 78 px at 1920 x 1080.
	var bad := {}
	var small := {"area": 9999.0, "click": 9999.0}
	_pages(func(w, name):
		var a: Array = w.list.filter(func(e): return e.k in ["area", "click"])
		var page := Rect2(0, 0, 2048, 1270)
		for i in a.size():
			if not page.encloses(a[i].r): bad["%s leaves the screen" % a[i].id] = name
			var least := minf(a[i].r.size.x, a[i].r.size.y)
			small[a[i].k] = minf(small[a[i].k], least)
			if least < 91.8: bad["%s is only %.1f units large" % [a[i].id, least]] = name
			for j in range(i + 1, a.size()):
				if a[i].id != a[j].id and a[i].r.grow(-2).intersects(a[j].r.grow(-2)): bad["%s lies on %s" % [a[i].id, a[j].id]] = name
		for e in w.list:
			if e.k == "text":
				var tw := Kit.width(e.t, e.s, e.w)
				var x: float = e.at.x - [0.0, tw / 2, tw][e.a]
				if x < 0 or x + tw > 2048 or e.at.y < 10 or e.at.y > 1260: bad["'%s' leaves the screen" % e.t] = name)
	for b in bad: check(false, b + " (first on %s)" % bad[b])
	check(bad.is_empty(), "all things are inside")
	for k in small:
		print("  smallest thing to press, %s: %.1f units (%.1f px at 1080p)" % [{"area": "with the focus on it", "click": "with the mouse alone"}[k], small[k], small[k] * 0.8504])
		check(small[k] < 9999.0, "things of the kind %s were measured" % k)
	return true


func test_everything_reachable_by_pad() -> bool:
	var bad := {}
	for state in STATES:
		var c = camp(STATES[state])
		c.s.points = 1
		var w = window(c, ["bench", "fire"])
		_chest_for(c, w, state)
		w.ui.saved = true
		w.ui.card = {"sign": "sun", "title": "a", "stop": true, "tiles": []}
		for p in ALL:
			w.show_page(p)
			if p == "bag": w._filter("all")
			var start: String = w.ui.focus
			if p == "bag": check(start.begins_with("recipe:"), "the bag opens on a recipe")
			var seen := {start: true}
			var todo := [start]
			while todo.size():
				var from: String = todo.pop_back()
				for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
					w.ui.focus = from
					if from.begins_with("recipe:"):
						# the page scrolls with the focus, so stand on the row first
						var i: int = c.book(w.ui.filter, w.ui.places).map(func(e): return e.id).find(from.substr(7))
						w.ui.scroll = clampi(w.ui.scroll, i / 5 - 4, i / 5)
					w.rebuild()
					w.move(d)
					if not seen.has(w.ui.focus):
						seen[w.ui.focus] = true
						todo.append(w.ui.focus)
			for a in w.areas():
				if not seen.has(a.id): bad["%s %s: %s cannot be reached" % [p, state, a.id]] = 1
			if p == "bag":
				for e in c.book("all", w.ui.places):
					if not seen.has("recipe:" + e.id): bad["bag %s: recipe %s cannot be reached" % [state, e.id]] = 1
		w.free()
	for b in bad: check(false, b)
	check(bad.is_empty(), "four directions reach everything")
	return true


func test_presses_for_the_first_pickaxe() -> bool:
	# Browser 0.6: 10 presses on the measured route, 5 on the shortest possible one (fixtures/ux_route.json).
	var c = camp({"wood": 3, "stone": 3, "herbs": 1})
	var w = window(c)
	var n := 1                                  # A at the bench opens the page
	w.open_bag(c.goal_id())
	same(w.ui.focus, "recipe:pickaxe", "it opens on the goal")
	while not c.s.tools.has("pickaxe") and n < 20:
		w.press("a")
		n += 1
	w.press("b")
	n += 1
	check(not w.is_open(), "closed")
	same(n, 4, "A at the bench, A, A, B")
	w.free()
	return true


func test_refusal_is_shown_in_the_window() -> bool:
	# DESIGN-003 found that refusals in 0.6 go to a message under the open menu
	var c = camp({"wood": 1})
	var w = window(c, [])
	var said := []
	w.did.connect(func(what, _arg): said.append(what))
	w.open_bag(c.goal_id())
	w.press("a")
	same(said, ["no"], "the scene hears it")
	check(w.is_open(), "the window stays")
	check(w.ui.say.size() > 0 and not w.ui.say.good, "the answer is part of the page")
	var words: Array = w.list.filter(func(e): return e.k == "text").map(func(e): return e.t)
	check(words.count(c.say("b_missing")) >= 1, "in words")
	check(w.list.any(func(e): return e.k == "pic" and e.id == c.missing("pickaxe")[0].pic), "and with the picture of what is missing")
	same(w.ui.focus, "recipe:pickaxe", "the focus does not jump")
	w.free()
	return true


func test_chest_page() -> bool:
	var c = _with_chest({"wood": 24, "stone": 3, "berries": 2})
	var w = window(c)
	var said := []
	w.did.connect(func(what, arg): said.append([what, arg]))
	w.open_chest(0)
	same(w.ui.focus, "mine:wood#0", "an empty chest: the focus starts in the bag")
	w.press("a")
	same([c.s.placed[0].items, c.in_bag("wood"), w.ui.focus], [{"wood": 20}, 4, "mine:wood#0"], "one press puts the whole stack in, the focus stays")
	w.press("a")
	same([c.s.placed[0].items, w.ui.focus], [{"wood": 24}, "mine:stone#0"], "the next press takes the next stack")
	w.press("a")
	w.press("a")
	same([c.s.bag, w.ui.focus], [{}, "mine:#0"], "the bag is empty and the focus is still on its side")
	w.press("a")
	same(c.s.placed[0].items, {"wood": 24, "stone": 3, "berries": 2}, "one press too many does nothing")
	check(not w.list.any(func(e): return e.k == "glyph" and e.g == "a"), "and the page does not offer A")
	check(w.move(Vector2.LEFT), "to the other side")
	check(w.ui.focus.begins_with("inside:"), "the chest")
	w.close()
	w.open_chest(0)
	same(w.ui.focus, "inside:wood#0", "a chest with things in it: the focus starts there")
	w.press("a")
	same([c.s.bag, w.ui.focus], [{"wood": 20}, "inside:wood#0"], "out comes a stack")
	w.press("x")
	same([c.s.bag, c.s.placed[0].items.wood], [{}, 24], "X puts all of the same kind back")
	check(not w.list.any(func(e): return e.k == "glyph" and e.g == "x"), "X is only offered when there is something for it")
	# a full bag is said on the page itself
	c.s.slots = 1
	c.add("herbs", 1)
	w.press("a")
	same([w.ui.say.text, c.s.bag, c.s.placed[0].items.wood], [c.say("b_full"), {"herbs": 1}, 24], "refused in words, nothing moved")
	same(said[-1], ["no", ""], "and heard")
	c.s.placed[0].items = {}
	for i in 20: c.s.placed[0].items["thing%d" % i] = 1
	w.ui.focus = "mine:herbs#0"
	w._move_stack("mine:herbs#0")
	same([w.ui.say.text, c.s.bag], [c.say("b_chest_full"), {"herbs": 1}], "a full chest says so too")
	w.press("b")
	same([w.ui.page, said[-1][0]], ["", "closed"], "B closes")
	w.free()
	return true


func test_way_back_keeps_its_place() -> bool:
	var c = camp()
	var w = window(c)
	w.show_page("pause")
	w.move(Vector2.DOWN)
	w.move(Vector2.DOWN)
	same(w.ui.focus, "settings", "third button")
	w.press("a")
	same([w.ui.page, w.ui.focus], ["settings", "lang:et"], "settings open on the language that is on, not on the first one")
	w.press("a")
	same(c.lang, "et", "so a second A changes nothing")
	w.press("b")
	same([w.ui.page, w.ui.focus], ["pause", "settings"], "back stands on the button that led away")
	w.press("b")
	check(not w.is_open(), "and once more leads to the game")
	w.show_page("goals")
	w.press("rb")
	same(w.ui.page, "skills", "tabs")
	w.press("lb")
	w.press("lb")
	same(w.ui.page, "bag", "tabs the other way")
	w.press("lb")
	same(w.ui.page, "map", "round")
	w.free()
	return true


func test_mouse() -> bool:
	var c = camp({"wood": 9, "stone": 9, "fiber": 3})
	var w = window(c, ["bench"], false)
	w.open_bag("pickaxe")
	var at := func(id: String) -> Vector2:
		for e in w.list:
			if e.k in ["area", "click"] and e.id == id: return w.offset() + e.r.get_center() * w.u()
		return Vector2.ZERO
	w.click(at.call("recipe:torch"))
	same([w.ui.sel, c.s.tools.has("torch")], ["torch", false], "the first click only chooses")
	w.click(at.call("do"))
	check(c.s.tools.has("torch"), "the large button makes it")
	w.click(at.call("recipe:pickaxe"))
	w.click(at.call("recipe:pickaxe"))
	check(c.s.tools.has("pickaxe"), "or a second click on the same thing")
	w.click(at.call("tab:map"))
	same(w.ui.page, "map", "tabs can be clicked")
	w.click(at.call("key:b"))
	check(not w.is_open(), "close can be clicked")
	w.free()
	return true


func test_nothing_is_lost_by_one_press() -> bool:
	# A new game needs two presses on two different places, and the first answer keeps the old one
	var c = camp()
	var w = window(c)
	var said := []
	w.did.connect(func(what, _arg): said.append(what))
	w.ui.saved = true
	w.show_page("title")
	same(w.ui.focus, "go_on", "the title offers the old game first")
	w.move(Vector2.DOWN)
	w.press("a")
	same([w.ui.page, w.ui.focus], ["new", "keep"], "the safe answer has the focus")
	w.press("a")
	same([w.ui.page, w.ui.focus], ["title", "new_game"], "it leads back")
	check(not said.has("start_over"), "nothing happened")
	w.press("a")
	w.move(Vector2.DOWN)
	w.press("a")
	check(said.has("start_over"), "only the second answer starts again")
	w.free()
	return true


func test_two_languages() -> bool:
	var c = camp({"wood": 3})
	var w = window(c)
	w.show_page("settings")
	w.move(Vector2.RIGHT)
	w.press("a")
	same([c.lang, w.ui.focus], ["en", "lang:en"], "English at once, and the focus stays")
	check(w.list.any(func(e): return e.k == "text" and e.t == "Settings"), "the page is drawn in English")
	w.press("b")
	w.show_page("bag")
	check(w.list.any(func(e): return e.k == "text" and e.t.replace("\n", " ") == c.recipe_name("pickaxe")), "names too")
	w.free()
	return true


func test_hud_signs() -> bool:
	# the sizes that hud.gd writes with, read from its text
	var t := FileAccess.get_file_as_string("res://ui/hud.gd")
	var r := RegEx.create_from_string("Kit\\.write\\(self, [^\\n]*?, ([0-9.]+) \\* k, ")
	var sizes := []
	for m in r.search_all(t): sizes.append(float(m.get_string(1)))
	check(sizes.size() >= 10, "found %d sizes" % sizes.size())
	for s in sizes: check(s >= 31.0, "HUD text of %.0f units" % s)
	for pair in [[Kit.TEXT, Kit.INK], [Kit.TEXT, Kit.INK_DEEP], [Color("33291c"), Color("fbf3dc")], [Color("a2491f"), Color("fbf3dc")], [Color("26352c"), Color("f7f0da")]]:
		var bg: Color = Color("6b7a4a").blend(pair[1])         # over a light meadow
		check(Kit.contrast(pair[0], bg) >= 4.5, "contrast %.1f" % Kit.contrast(pair[0], bg))
	return true


# ================================================================ the ground
func _yard() -> RefCounted:
	return Yard.new(JSON.parse_string(FileAccess.get_file_as_string("res://layout.json")))


func _all(_k: String) -> bool:
	return true


func test_yard_walking_never_sticks() -> bool:
	var y = _yard()
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var p := Vector2(0, -0.03)
	check(y.free_at(p), "Simm starts on free ground")
	var way := Vector2.RIGHT
	var out := 0
	var seen := {}
	for i in 6000:
		if i % 25 == 0: way = Vector2.RIGHT.rotated(rng.randf() * TAU)
		p = y.walk(p, way * 0.032)
		if not y.inside(y.clamp_in(p)) and y.clamp_in(p).distance_to(p) > 0.01: out += 1
		if not y.free_at(p.move_toward(Vector2(0.5, -0.5), 0.002), 0.17): out += 1
		seen[Vector2i((p * 2.0).round())] = true
	same(out, 0, "steps that ended in a thing or outside the clearing")
	check(seen.size() > 70, "the walk came around in the clearing (%d half metre fields)" % seen.size())
	# from every free place there is a way in at least three of eight directions
	var tight := 0
	var places := 0
	for x in range(-13, 18):
		for z in range(-20, 7):
			var q := Vector2(x, z) * 0.25
			if not y.free_at(q): continue
			places += 1
			var n := 0
			for d in 8:
				if y.walk(q, Vector2.RIGHT.rotated(d * TAU / 8) * 0.3).distance_to(q) > 0.15: n += 1
			if n < 3: tight += 1
	check(places > 200, "free places tested (%d)" % places)
	same(tight, 0, "places where Simm is stuck")
	return true


func test_yard_everything_can_be_used() -> bool:
	var y = _yard()
	var kinds := {}
	for key in y.things:
		var kind: String = y.things[key].kind
		kinds[kind] = kinds.get(kind, 0) + 1
		var q: Vector2 = y.stand(key, Vector2.ZERO, _all)
		check(q != Vector2.INF and y.free_at(q), "%s: there is a place to stand" % key)
		check(y.gap(key, q) <= Yard.REACH, "%s: it is in reach from there" % key)
		var f: Vector2 = (y.things[key].at - q).normalized()
		same(y.pick(q, f, _all), key, "chosen from its own place")
		for other in y.things:
			if other != key and (y.things[other].at as Vector2).distance_to(q) < 1.6 and y.pick(q, f, _all, other) != key: check(false, "%s stays chosen instead of %s" % [other, key])
		same(y.pick(q, f, func(k): return k != key) == key, false, "%s is not chosen when it is gone" % key)
	# what the way to the first pickaxe, the fire and the raised bed needs is there
	check(kinds.get("branch", 0) >= 3 and kinds.get("pebble", 0) >= 3 and kinds.get("herb", 0) >= 1 and kinds.get("tree", 0) >= 2, "enough for the first tools (%s)" % kinds)
	for k in ["bench", "tent", "boulder", "leina", "bronkings"]: same(kinds.get(k, 0), 1, k)
	return true


func test_yard_choice_does_not_flicker() -> bool:
	# from one thing to its neighbour the choice changes once, on the way back once, and not at the same spot
	var y = _yard()
	var pairs := 0
	for a in y.things:
		for b in y.things:
			var pa: Vector2 = y.things[a].at
			var pb: Vector2 = y.things[b].at
			if a >= b or y.solids.has(a) or y.solids.has(b) or pa.distance_to(pb) > 1.1: continue
			var only := func(k: String) -> bool: return k in [a, b]
			var side := (pb - pa).orthogonal().normalized() * 0.3
			var f := -side.normalized()
			var now := ""
			var there := 0
			var back := 0
			var t1 := 0.0
			var t2 := 0.0
			for i in 101:
				var n: String = y.pick(pa.lerp(pb, i / 100.0) + side, f, only, now)
				if now != "" and n != now:
					there += 1
					t1 = i / 100.0
				now = n
			for i in 101:
				var n: String = y.pick(pb.lerp(pa, i / 100.0) + side, f, only, now)
				if n != now:
					back += 1
					t2 = 1.0 - i / 100.0
				now = n
			pairs += 1
			same([there, back], [1, 1], "changes between %s and %s" % [a, b])
			check(t1 > t2, "%s and %s: the choice holds a little (%.2f, %.2f)" % [a, b, t1, t2])
	check(pairs >= 5, "pairs of neighbours tested (%d)" % pairs)
	# a thing the goal needs wins against a neighbour that is a little nearer
	var log_a: String = y.near("log_a", Vector2(-1.71, -0.83))
	var spot: Vector2 = y.things[log_a].at + Vector2(0.18, -0.02)
	same(y.pick(spot, Vector2(-1, -0.3).normalized(), _all, "tent", {}, {log_a: true}), log_a, "the branch that the goal needs, not the tent beside it")
	return true


func test_yard_ways_for_the_mouse() -> bool:
	var y = _yard()
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	for i in 60:
		var a: Vector2 = y.push(Vector2(rng.randf_range(-3, 4), rng.randf_range(-4.8, 1.5)))
		var b: Vector2 = y.push(Vector2(rng.randf_range(-3, 4), rng.randf_range(-4.8, 1.5)))
		var w: PackedVector2Array = y.path(a, b)
		var p := a
		for q in w:
			for s in 200:
				if p.distance_to(q) < 0.06: break
				p = y.walk(p, (q - p).limit_length(0.03))
		if p.distance_to(b) > 0.25: check(false, "way %s to %s ends at %s" % [a, b, p])
	check(true, "60 ways end where the mouse pointed")
	var out: PackedVector2Array = y.path(Vector2.ZERO, Vector2(9, 9))
	check(out.size() > 0 and y.inside(out[-1]), "a click outside the clearing leads to its edge")
	return true


func test_yard_free_ground_is_one_piece() -> bool:
	# After every change of the layout: Simm can get from every free place to every other one, and nothing lies out of reach behind a tree
	const C := 0.10
	var y = _yard()
	var free := {}
	for i in range(-34, 46):
		for j in range(-52, 19):
			if y.free_at(Vector2(i, j) * C): free[Vector2i(i, j)] = true
	var all := free.size()
	var todo := [Vector2i(7, -6)]
	check(free.erase(todo[0]), "the middle of the clearing is free")
	while todo.size():
		var q: Vector2i = todo.pop_back()
		for d in [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.UP, Vector2i.DOWN]:
			if free.erase(q + d): todo.append(q + d)
	check(all > 2500, "free places on a net of 10 cm (%d)" % all)
	check(free.size() <= 6, "places cut off from the middle (%d): %s" % [free.size(), free.keys()])
	return true


func test_yard_building() -> bool:
	var y = _yard()
	var c = Camp.new()
	for e in c.data.recipes:
		var id: String = e.id
		if not e.get("build", false): continue
		var places := 0
		var spot := Vector2.INF
		for x in range(-12, 18):
			for z in range(-19, 7):
				var q := Vector2(x, z) * Yard.GRID
				if y.fits(id, q, 0, _all):
					places += 1
					spot = q
		check(places >= 8, "%s fits in at least 8 places of the clearing (%d)" % [id, places])
		if spot == Vector2.INF: continue
		var n: int = y.solids.size()
		y.add_piece("built_1", id, spot, 0)
		same(y.fits(id, spot, 0, _all), false, "%s: not twice in the same place" % id)
		same(y.solids.size(), n + 1, "%s: one more thing" % id)
		y.remove_piece("built_1")
		same([y.fits(id, spot, 0, _all), y.solids.size()], [true, n], "%s: free again" % id)
		for d in 8:
			for t in 8:
				var q: Vector2 = y.in_front(id, Vector2(0.4, -0.3), Vector2.RIGHT.rotated(d * TAU / 8), t)
				if Yard.distance(Yard.piece(id, q, t), Vector2(0.4, -0.3)) < Yard.BODY: check(false, "%s turned %d stands on Simm" % [id, t])
	same(y.fits("fire", Vector2(1.14, -2.24), 0, _all), false, "not in the bench")
	same(y.fits("fire", Vector2(9, 9), 0, _all), false, "not outside")
	var loose := 0
	for key in y.things:
		if y.solids.has(key) or not y.fits("fire", y.things[key].at, 0, func(k): return k != key): continue
		loose += 1
		same(y.fits("fire", y.things[key].at, 0, _all), false, "%s lies there; when it is taken the fire fits" % key)
	check(loose >= 2, "loose things tried (%d)" % loose)
	var free := Vector2(0.25, 0.5)
	same([y.fits("fire", free, 0, _all), y.fits("fire", free, 0, _all, [free + Vector2(0.3, 0)])], [true, false], "not on somebody's feet")
	return true


func test_yard_preview_starts_on_free_ground() -> bool:
	var y = _yard()
	var middle := Vector2(0.4, -0.3)
	var turned := 0
	for id in ["fire", "garden", "chest", "table", "bed", "yardLamp"]:
		for key in ["bench", "tent", "boulder"]:
			var p: Vector2 = y.stand(key, middle, _all)
			for d in 12:
				var facing := Vector2.RIGHT.rotated(d * TAU / 12)
				var way: Vector2 = y.clear_way(id, p, facing, 0, _all)
				var room := func(w: Vector2) -> bool: return y.fits(id, y.in_front(id, p, w, 0), 0, _all)
				var least := 999.0
				for k in 12:
					if room.call(facing.rotated(k * TAU / 12)): least = minf(least, absf(rad_to_deg(facing.angle_to(facing.rotated(k * TAU / 12)))))
				if least == 999.0:
					same(way, facing, "%s at the %s: no room anywhere, Simm does not turn" % [id, key])
					continue
				if not room.call(way) or absf(absf(rad_to_deg(facing.angle_to(way))) - least) > 0.1: check(false, "%s at the %s: starts at %.0f degrees, room at %.0f" % [id, key, rad_to_deg(facing.angle_to(way)), least])
				turned += 1 if least > 0.0 else 0
	check(turned >= 30, "cases in which Simm turns to free ground (%d)" % turned)
	same(y.clear_way("fire", Vector2(9, 9), Vector2.DOWN, 0, _all), Vector2.DOWN, "nothing fits outside: Simm does not turn")
	return true


func test_yard_mined_boulder() -> bool:
	var y = _yard()
	var at: Vector2 = y.solids["boulder"].at
	same([y.free_at(at), y.fits("fire", at, 0, _all)], [false, false], "the boulder is in the way")
	y.open("boulder", true)
	same([y.free_at(at), y.fits("fire", at, 0, _all)], [true, false], "mined: Simm can walk there, nothing can be built there")
	y.open("boulder", false)
	check(not y.free_at(at) and y.free_at(y.push(at)), "back again: whoever stands there is put beside it")
	return true


func test_yard_only_pebbles_lie_at_a_foot() -> bool:
	# The rule that brings a small thing at the foot of a big one into reach is made for the pebbles around the boulder.
	# A plant that grows inside a big thing is scenery: nobody picks it through the wall of the tent.
	var y = _yard()
	var foot: Array = y.things.keys().filter(func(k): return y.things[k].get("foot", false))
	check(foot.size() >= 1, "small things at the foot of a big one (%d)" % foot.size())
	for key in foot: same(y.things[key].kind, "pebble", key)
	for e in [["herbs_hb001", false], ["log_a", false], ["stone_a", true]]:
		var z = Yard.new({"items": [{"asset": "tent", "pos": [-1.74, 0.0, -1.65], "yaw": -29.0, "scale": 0.98}, {"asset": e[0], "pos": [-2.182, 0.0, -1.575], "yaw": 0.0, "scale": 1.0}]})
		check(Yard.distance(z.solids.tent, Vector2(-2.182, -1.575)) < -0.10, "it lies inside the tent")
		same(z.things.has(e[0] + "_1"), e[1], "%s inside the tent can be chosen" % e[0])
	return true


func test_yard_stepping_aside() -> bool:
	# A lifted thing goes back to its place while somebody stands there: they end on free ground, also between other things
	var y = _yard()
	var rng := RandomNumberGenerator.new()
	rng.seed = 12
	var tried := 0
	var narrow := 0
	for i in 1200:
		var id: String = ["chest", "bed", "garden", "fire", "furnace", "table", "wall"][i % 7]
		var at := Vector2(rng.randi_range(-11, 16), rng.randi_range(-18, 5)) * Yard.GRID
		var turn := rng.randi() % 8
		if not y.fits(id, at, turn, _all): continue
		y.add_piece("it", id, at, turn)
		for k in 3:
			var other: String = ["chest", "wall", "table", "garden"][rng.randi() % 4]
			var q: Vector2 = at + Vector2(rng.randi_range(-4, 4), rng.randi_range(-4, 4)) * Yard.GRID
			var how := rng.randi() % 8
			if y.fits(other, q, how, _all): y.add_piece("other_%d" % k, other, q, how)
		var o: Dictionary = y.solids["it"]
		var p: Vector2 = at + Yard._turned(Vector2(rng.randf_range(-1, 1), rng.randf_range(-1, 1)) * o.half, o.turn)
		y.take_solid("it")
		var free: bool = y.free_at(p)
		y.put_solid("it", o)
		if free:
			tried += 1
			if y._in_something(y.push(p), Yard.BODY): narrow += 1
			for body in [Yard.BODY, 0.13]:
				var q: Vector2 = y.step_aside("it", p, _all, body)
				if y._in_something(q, body) or y.clamp_in(q).distance_to(q) > 0.001: check(false, "%s at %s turned %d: from %s to %s" % [id, at, turn, p, q])
				if q.distance_to(p) > 1.6: check(false, "%s at %s: %.2f m is too far" % [id, at, q.distance_to(p)])
			var far: Vector2 = y.push(p + Vector2.RIGHT.rotated(rng.randf() * TAU) * 1.5)
			if y.free_at(far) and y.step_aside("it", far, _all).distance_to(far) > 0.001: check(false, "%s at %s: somebody at %s is not in the way and still has to go" % [id, at, far])
		for key in ["it", "other_0", "other_1", "other_2"]:
			if y.things.has(key): y.remove_piece(key)
	check(tried >= 200, "tried %d times" % tried)
	check(narrow >= 5, "times when the shortest way ends in a neighbour (%d)" % narrow)
	print("  stepping aside: %d places tried, in %d the shortest way ends in a neighbour" % [tried, narrow])
	return true


func test_manifest_names_every_file() -> bool:
	# The manifest says where each model and picture comes from. After a file was replaced run python3 fixtures/build_manifest.py
	var known := {}
	for e in JSON.parse_string(FileAccess.get_file_as_string("res://fixtures/manifest.json")).files:
		known[e.file] = true
		same([e.has("origin") != e.has("made_by"), FileAccess.get_sha256("res://" + e.file)], [true, e.sha256], "%s: one origin, and the file is the one in the manifest" % e.file)
	for dir in ["assets", "items", "icons"]:
		for f in DirAccess.get_files_at("res://" + dir):
			if f.ends_with(".glb") or (dir == "icons" and f.ends_with(".png")): check(known.has(dir + "/" + f), "%s/%s is in the manifest" % [dir, f])
	check(known.size() > 100, "files in the manifest (%d)" % known.size())
	return true


# ---------------------------------------------------------------- the creatures of the night
func _dark(calm := false) -> Dictionary:
	var c = Camp.new()
	c.options.calm = calm
	c.s.time = float(c.data.night_from) + 1.0
	var y = _yard()
	return {"c": c, "y": y, "n": Night.new(c, y), "simm": Vector2(-0.001, -0.032), "seen": []}


func _let(d: Dictionary, seconds: float, lights := [], waiting := false) -> Array:
	# the night goes on. Returns what happened
	var out := []
	for i in roundi(seconds * 30.0):
		for e in d.n.step(1.0 / 30.0, d.simm, lights, waiting): out.append(e)
	return out


func _kinds(list: Array, kind: String) -> int:
	return list.filter(func(e): return e.kind == kind).size()


func test_night_numbers_stand_in_the_source() -> bool:
	# Numbers of browser 0.6, src/game.js 385 to 477 and src/model.js 222: pixels there, metres here, one factor for all
	var px := 1.9 / 105.0
	for q in [[Night.START, 260.0], [Night.SPEED, 23.0], [Night.FLEE, 55.0], [Night.FIRE, 150.0], [Night.TORCH, 110.0], [Night.TOUCH, 25.0], [Night.REACH, 52.0]]: check(is_equal_approx(q[0], q[1] * px), "%s px" % q[1])
	same([Night.MANY, Night.HITS, Night.SAFE, Night.XP, Night.LEFT], [4, 2, 2.0, 8, {"cloth": 2, "bone": 1}], "four, two hits, two seconds, eight points, cloth and bone")
	check(Night.SPEED * 4.0 < 1.9, "Simm can always walk away")
	return true


func test_night_four_come_from_the_edge() -> bool:
	var d := _dark()
	d.c.s.time = float(d.c.data.night_from) - 2.0
	same([_let(d, 1.0).size(), d.n.list.size()], [0, 0], "nobody by day or in the evening")
	d.c.s.time = float(d.c.data.night_from)
	var out := _let(d, 0.1)
	same(out.map(func(e): return e.kind), ["night"], "the night is announced once")
	out = _let(d, 6.0)
	same([_kinds(out, "night"), _kinds(out, "shape"), d.n.list.size()], [0, 4, 4], "four take shape")
	for e in out.filter(func(q): return q.kind == "shape"): check(e.at.distance_to(d.simm) >= Night.ROOM and d.y.inside(e.at), "at the edge, away from Simm: %s" % e.at)
	var far: float = d.n.list.map(func(e): return e.at.distance_to(d.simm)).min()
	for i in 40:
		_let(d, 0.5)
		for e in d.n.list: check(d.y.free_at(e.at, 0.17) or e.state == "mist", "nobody stands in a tree or outside the clearing: %s" % e.at)
	check(d.n.list.any(func(e): return e.at.distance_to(d.simm) < far or e.state in ["mist", "oh"]), "and they come nearer")
	return true


func test_night_light_melts_them() -> bool:
	var d := _dark()
	_let(d, 6.0)
	var e: Dictionary = d.n.list[0]
	same(e.state, "walk", "one that walks")
	var torch := [{"at": e.at + Vector2(0.5, 0), "r": Night.TORCH}]
	var out := _let(d, 0.4, torch)
	same([e.state, _kinds(out, "oh") >= 1, e.melt > 0.2 and e.melt < 0.7], ["oh", true, true], "it is surprised and starts to melt")
	_let(d, 2.0)
	same([e.state, e.melt], ["walk", 0.0], "without the light it is whole again")
	torch[0].at = e.at
	out = _let(d, 1.2, torch)
	same([e.state, e.melt, _kinds(out, "mist") >= 1], ["mist", 1.0, true], "with it only mist is left")
	same([d.c.s.xp, d.c.s.health, d.c.s.tufts], [int(d.c.data.start.xp), float(d.c.data.start.health), []], "no points, no hearts, nothing left behind: light is the peaceful way")
	_let(d, Night.AGAIN - 1.0, [{"at": d.simm, "r": Night.TORCH}])
	out = _let(d, 4.0, [{"at": d.simm, "r": Night.TORCH}])
	check(_kinds(out, "shape") >= 1, "later it takes shape again")
	return true


func test_night_no_flicker_at_the_border() -> bool:
	# Simm trembles with the torch, so the border of the light passes over one creature again and again: it steps back instead of melting and coming back all the time
	var d := _dark()
	_let(d, 6.0)
	var e: Dictionary = d.n.list[0]
	d.n.list = [e]
	var way: Vector2 = (e.at - d.simm).normalized()
	var out := []
	var simm: Vector2 = d.simm
	for i in 300:
		d.simm = simm if i % 2 else simm + way * 0.03
		if i == 0: e.at = d.simm + way * (Night.TORCH - 0.01)
		out += _let(d, 1.0 / 30.0, [{"at": d.simm, "r": Night.TORCH}])
	check(_kinds(out, "oh") <= 1 and _kinds(out, "mist") == 0, "surprised once at most: %d times" % _kinds(out, "oh"))
	check(e.at.distance_to(simm) > Night.TORCH + 0.05, "and it stands in the dark: %.2f m" % e.at.distance_to(simm))
	same([e.state, e.melt], ["walk", 0.0], "whole again")
	return true


func test_night_a_fire_is_a_safe_place() -> bool:
	# Simm at a fire, or with the torch in the hand, for a whole night: no heart is lost
	for q in [["fire", Vector2(0.25, -0.75)], ["torch", Vector2.ZERO], ["yardLamp", Vector2(0.6, 0.2)]]:
		var d := _dark()
		var at: Vector2 = d.simm if q[0] == "torch" else q[1]
		var out := _let(d, 60.0, [{"at": at, "r": Night.light_of(q[0])}])
		same([_kinds(out, "touch"), _kinds(out, "night")], [0, 1], "%s keeps everybody away" % q[0])
		check(d.n.list.all(func(e): return e.at.distance_to(at) >= Night.light_of(q[0]) - 0.02), "they stay outside the light of %s" % q[0])
	same([Night.light_of("fire"), Night.light_of("beacon"), Night.light_of("torch"), Night.light_of("furnace")], [Night.FIRE, Night.FIRE, Night.TORCH, Night.TORCH], "big and small lights")
	return true


func test_night_a_touch_costs_one_heart() -> bool:
	var d := _dark()
	var out := _let(d, 3.0)
	var t := 3.0
	while _kinds(out, "touch") == 0 and t < 60.0:
		out += _let(d, 0.5)
		t += 0.5
	same(_kinds(out, "touch"), 1, "somebody who only stands there is touched after a while (%.1f s)" % t)
	check(t > 8.0, "but not at once")
	check(d.n.safe > 1.0, "then nobody can touch Simm for two seconds")
	check(d.n.list.any(func(e): return e.state == "oh" and e.poof), "and the creature turns to mist itself")
	for k in [[0, 2.0], [1, 3.0]]:
		var q := _dark()
		if k[0]: q.c.s.skills["guardian"] = 1
		_let(q, 6.0)
		for e in q.n.list: e.at = q.simm + Vector2(0.1 * e.n, 0.1)
		out = _let(q, 0.1)
		same([_kinds(out, "touch"), is_equal_approx(q.n.safe, k[1]) or q.n.safe > k[1] - 0.1], [1, true], "four at once still cost one heart; %s seconds of rest" % k[1])
	same([d.c.hurt(1), d.c.s.health], [false, float(d.c.data.start.health) - 1.0], "one heart")
	same([d.c.hurt(9), d.c.s.health], [true, 0.0], "never less than none")
	return true


func test_night_two_hits() -> bool:
	var d := _dark()
	_let(d, 6.0)
	same(d.n.hit(d.simm), {}, "a swing into the air")
	var e: Dictionary = d.n.list[1]
	e.at = d.simm + Vector2(0.7, 0.0)
	same(d.n.near(d.simm).n, 1, "this one is in reach")
	var r: Dictionary = d.n.hit(d.simm)
	same([r.last, e.hits, e.at.distance_to(d.simm) > 0.9], [false, 1, true], "the first hit makes it hop back")
	e.at = d.simm + Vector2(0.7, 0.0)
	r = d.n.hit(d.simm)
	same([r.last, d.n.near(d.simm)], [true, {}], "with the second it falls apart")
	_let(d, 3.0, [], true)
	same(d.n.list.size(), 3, "and stays away for this night")
	d.c.s.skills["combat"] = 1
	d.n.list[0].at = d.simm + Vector2(0.5, 0.0)
	same(d.n.hit(d.simm).last, true, "with the skill for fights one hit is enough, as in 0.6")
	return true


func test_night_home_protects() -> bool:
	# a ring of walls round Simm: nobody finds a way in
	var d := _dark()
	var n := 0
	for x in range(-2, 3):
		for z in range(-2, 3):
			if maxi(absi(x), absi(z)) != 2: continue
			n += 1
			d.y.add_piece("built_%d" % n, "wall", Vector2(0.25 + x * 0.5, -0.5 + z * 0.5), 0)
	d.simm = Vector2(0.25, -0.5)
	var out := _let(d, 60.0)
	same(_kinds(out, "touch"), 0, "nobody comes through the walls")
	check(d.n.list.filter(func(e): return e.state == "walk").size() >= 3, "they stand outside")
	return true


func test_night_they_wait() -> bool:
	var d := _dark()
	_let(d, 6.0)
	var at: Array = d.n.list.map(func(e): return e.at)
	var out := _let(d, 20.0, [], true)
	same([d.n.list.map(func(e): return e.at), _kinds(out, "touch")], [at, 0], "while Simm talks or builds they stand still")
	return true


func test_night_calm() -> bool:
	var d := _dark(true)
	var out := _let(d, 60.0)
	same([out, d.n.list.size()], [[{"kind": "night", "calm": true}], 0], "a calm night: nobody comes")
	d = _dark()
	_let(d, 6.0)
	d.c.options.calm = true
	out = _let(d, 1.5)
	same([_kinds(out, "leave"), d.n.list.size(), _kinds(out, "touch")], [4, 0, 0], "switched on in the middle of a night they melt away")
	d.c.options.calm = false
	same([_let(d, 20.0).size(), d.n.list.size()], [0, 0], "switched off again they come with the next night, not at once")
	d.c.s.day += 1
	_let(d, 6.0)
	same(d.n.list.size(), 4, "the next night")
	same(Camp.new().options.calm, false, "the switch is off at the start, as 0.6 has these nights")
	d.c.options.calm = true
	d.c.fresh()
	same(d.c.options.calm, true, "a new adventure keeps the switch")
	return true


func test_night_ends() -> bool:
	var d := _dark()
	_let(d, 6.0)
	d.c.s.time = 1.0
	d.c.s.day += 1
	var out := _let(d, 1.5)
	same([_kinds(out, "leave"), d.n.list.size()], [4, 0], "in the morning light they are gone")
	d.c.s.time = float(d.c.data.night_from) + 1.0
	same(_kinds(_let(d, 6.0), "shape"), 4, "and in the evening they are back")
	d.n.clear()
	same([d.n.list.size(), d.n.safe], [0, 0.0], "sleep: nobody is there")
	return true


func test_night_tuft_goes_into_the_bag() -> bool:
	var c = Camp.new()
	c.s.tufts.append({"at": Vector2.ZERO, "items": {"cloth": 2, "bone": 1}})
	while c.stacks().size() < c.s.slots - 1: c.add("wood", 1)
	var bag: Dictionary = c.s.bag.duplicate()
	same([c.pick_tuft(0), c.s.bag, c.s.tufts.size()], [{"ok": false, "why": "full"}, bag, 1], "room for one of the two only: nothing is taken, it stays there")
	c.s.bag.clear()
	same([c.pick_tuft(0).ok, c.in_bag("cloth"), c.in_bag("bone"), c.s.tufts], [true, 2, 1, []], "with room everything goes into the bag")
	return true
