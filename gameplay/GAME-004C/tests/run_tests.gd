extends SceneTree
## GAME-004C headless tests. From gameplay/GAME-004C run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Rules := preload("res://skill_rules.gd")
const Effects := preload("res://skill_effects.gd")
const DemoScene := preload("res://demo/skill_trial.tscn")
const DemoText := preload("res://demo/demo_text.gd")
const Trial := preload("res://demo/trial_controller.gd")

const TESTS := [
	"test_goldens_present",
	"test_skill_table",
	"test_xp_levels",
	"test_xp_sequences",
	"test_xp_sources",
	"test_upgrade_matrix",
	"test_upgrade_hurt",
	"test_purchase_sequences",
	"test_refused_purchase_changes_nothing",
	"test_all_ranks_and_order",
	"test_effect_health_melee_bow",
	"test_effect_costs",
	"test_effect_gathering",
	"test_effect_jump",
	"test_effect_nups",
	"test_effect_fights",
	"test_star_rank_and_animals",
	"test_codex_pc_results",
	"test_menu_moves",
	"test_menu_panels",
	"test_menu_purchases",
	"test_menu_hold_and_stick",
	"test_menu_reopen",
	"test_trace_each_skill",
	"test_needs_before_effect",
	"test_checkpoint_round_trip",
	"test_checkpoint_resume_equals_uninterrupted",
	"test_checkpoint_old_and_odd",
	"test_reset_and_death",
	"test_scene_learn_keyboard_and_pad",
	"test_scene_focus_moves",
	"test_scene_pad_repeat",
	"test_scene_trials",
	"test_scene_checkpoint",
	"test_scene_controls",
	"test_demo_text_complete",
]

var _checks := 0
var _failures := 0
var _current := ""
var rules_golden: Dictionary
var menu_golden: Dictionary


func _initialize() -> void:
	# Start on the first frame so added scenes get _ready like in the game.
	process_frame.connect(_run, CONNECT_ONE_SHOT)


## A GDScript runtime error stops a test function without raising. Every test
## returns true as its last line, so a stopped test is counted as a failure.
func _run() -> void:
	rules_golden = _load("res://fixtures/browser_rules.json")
	menu_golden = _load("res://fixtures/browser_menu.json")
	for t in TESTS:
		_current = t
		var before := _failures
		var finished = call(t)
		check(finished == true, "ran to the end without a script error")
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-004C: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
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
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func near(a, b) -> bool:
	if a == null or b == null:
		return a == b
	return abs(float(a) - float(b)) < 1e-9


## A golden progression {level, xp, points, health, skills} against a module one.
func same_prog(g: Dictionary, p: Dictionary) -> bool:
	if int(g.level) != int(p.level) or int(g.xp) != int(p.xp) or int(g.points) != int(p.points) or int(g.health) != int(p.health):
		return false
	var gk: Array = g.skills.keys()
	var pk: Array = p.skills.keys()
	gk.sort()
	pk.sort()
	if not same(gk, pk):
		return false
	for k in gk:
		if int(g.skills[k]) != int(p.skills[k]):
			return false
	return true


func prog_from(g: Dictionary) -> Dictionary:
	var s := {}
	for k in g.skills:
		s[k] = int(g.skills[k])
	return {"level": int(g.level), "xp": int(g.xp), "points": int(g.points), "health": int(g.health), "skills": s}


func skills_of(d: Dictionary) -> Dictionary:
	var s := {}
	for k in d:
		s[k] = int(d[k])
	return s


# ---------------------------------------------------------------- goldens

func test_goldens_present() -> bool:
	check(rules_golden.has("source_sha256") and rules_golden.source_sha256.has("src/game.js"), "rule golden has source hashes")
	check(menu_golden.has("source_sha256") and menu_golden.source_sha256.has("src/style.css"), "menu golden has source hashes")
	check(rules_golden.source_sha256["src/game.js"] == menu_golden.source_sha256["src/game.js"], "both goldens recorded from the same game.js")
	check(rules_golden.source_sha256["src/model.js"] == menu_golden.source_sha256["src/model.js"], "both goldens recorded from the same model.js")
	check(menu_golden.errors.size() == 0, "the browser raised no page errors while recording")
	check(int(menu_golden.viewport[0]) == 1920 and int(menu_golden.viewport[1]) == 1080, "menu recorded at 1920 × 1080")
	for k in ["xp_levels", "xp_sequences", "upgrade_matrix", "purchase_sequences", "costs", "resources", "bow", "slowed", "nest", "fights"]:
		check(rules_golden.get(k, []).size() > 0, "rule golden has " + k)
	for k in ["moves", "panels", "purchases", "hold", "reopen"]:
		check(menu_golden.get(k, []).size() > 0, "menu golden has " + k)
	check(menu_golden.moves.size() == 52, "13 nodes × 4 directions recorded")
	check(menu_golden.panels.size() == 104, "13 nodes × 4 states × 2 languages recorded")
	return true


func test_skill_table() -> bool:
	var g: Array = rules_golden.skills
	check(g.size() == Rules.SKILLS.size() and g.size() == 13, "13 skills")
	for i in g.size():
		var a: Dictionary = g[i]
		var b: Dictionary = Rules.SKILLS[i]
		check(a.id == b.id and a.branch == b.branch and a.requires == b.requires and int(a.max) == int(b.max), "skill %d %s matches browser order and fields" % [i, a.id])
		check(Rules.TEXT.et.names[a.id] == a.name, "Estonian name " + a.id)
		check(Rules.TEXT.et.descriptions[a.id] == a.description, "Estonian description " + a.id)
	check(same(Rules.menu_order(), menu_golden.dom_order), "menu order is the browser's DOM order")
	check(same(Rules.fresh(), prog_from(rules_golden.fresh)) or same_prog(rules_golden.fresh, Rules.fresh()), "fresh progression matches freshState")
	check(Rules.total_ranks() == 22, "22 ranks in total")
	return true


# ---------------------------------------------------------------- XP

func test_xp_levels() -> bool:
	for row in rules_golden.xp_levels:
		var lv := int(row.level)
		check(Rules.xp_to_next(lv) == int(row.need), "level %d needs %d" % [lv, int(row.need)])
		var p := Rules.fresh()
		p.level = lv
		var a := Rules.gain_xp(p, int(row.need) - 1)
		var b := Rules.gain_xp(p, int(row.need))
		check(same([a.level, a.xp, a.points], [int(row.below[0]), int(row.below[1]), int(row.below[2])]), "one short of level %d" % (lv + 1))
		check(same([b.level, b.xp, b.points], [int(row.at[0]), int(row.at[1]), int(row.at[2])]), "exactly level %d" % (lv + 1))
	for row in rules_golden.total_to_reach:
		check(Rules.total_xp_to_reach(int(row.level)) == int(row.xp), "total XP to reach level %d" % int(row.level))
	check(Rules.total_xp_to_reach(23) == 8855, "every rank needs level 23 at 8,855 XP")
	return true


func test_xp_sequences() -> bool:
	for seq in rules_golden.xp_sequences:
		var p := Rules.fresh()
		p.level = int(seq.start[0])
		p.xp = int(seq.start[1])
		p.points = int(seq.start[2])
		for i in seq.amounts.size():
			p = Rules.gain_xp(p, int(seq.amounts[i]))
			var g: Array = seq.after[i]
			check(same([p.level, p.xp, p.points], [int(g[0]), int(g[1]), int(g[2])]), "XP sequence %s step %d" % [str(seq.amounts), i])
	for row in rules_golden.xp_from:
		var p := Rules.fresh()
		p.level = int(row.start[0])
		p.xp = int(row.start[1])
		p.points = int(row.start[2])
		var q := Rules.gain_xp(p, int(row.amount))
		check(same([q.level, q.xp, q.points], [int(row.after[0]), int(row.after[1]), int(row.after[2])]), "XP from %s + %d" % [str(row.start), int(row.amount)])
	# Overflow through several levels in one gain.
	var big := Rules.gain_xp(Rules.fresh(), 400)
	check(big.level == 5 and big.xp == 50 and big.points == 4, "400 XP at once: level 5, 50 XP, 4 points")
	var p0 := Rules.fresh()
	var p1 := Rules.gain_xp(p0, 35)
	check(p0.level == 1 and p0.xp == 0, "gain_xp leaves its input unchanged")
	check(p1.level == 2, "35 XP is level 2")
	return true


func test_xp_sources() -> bool:
	var g: Array = rules_golden.xp_sources
	check(g.size() == Rules.XP_SOURCES.size(), "18 XP sources")
	for i in min(g.size(), Rules.XP_SOURCES.size()):
		var a: Dictionary = g[i]
		var b: Dictionary = Rules.XP_SOURCES[i]
		check(a.file == b.file and int(a.line) == int(b.line) and int(a.amount) == int(b.amount) and bool(a.names_point) == bool(b.names_point), "XP source %s:%d" % [a.file, int(a.line)])
	var naming := Rules.XP_SOURCES.filter(func(x): return x.names_point)
	check(naming.size() == 1 and naming[0].what == "fell", "only felling says the new point")
	return true


# ---------------------------------------------------------------- purchases

func test_upgrade_matrix() -> bool:
	for row in rules_golden.upgrade_matrix:
		var p := prog_from(row.before)
		var charm := bool(row.charm)
		check(Rules.can_learn(p, row.id) == bool(row.can), "can_learn %s from %s" % [row.id, JSON.stringify(row.before)])
		var res := Rules.learn(p, row.id, charm)
		check(res.ok == bool(row.ok), "learn %s ok" % row.id)
		check(same_prog(row.after, res.progression), "learn %s result from %s" % [row.id, JSON.stringify(row.before)])
		check(same_prog(row.before, p), "learn left its input unchanged")
	return true


func test_upgrade_hurt() -> bool:
	for row in rules_golden.upgrade_hurt:
		var res := Rules.learn(prog_from(row.before), row.id)
		check(res.ok == bool(row.ok) and same_prog(row.after, res.progression), "hurt player learns %s" % row.id)
	return true


func test_purchase_sequences() -> bool:
	var n := 0
	for seq in rules_golden.purchase_sequences:
		var p := Rules.fresh()
		var charm := bool(seq.charm)
		if charm:
			p.health = Rules.max_health(p.skills, true)
		for op in seq.ops:
			if op.op == "xp":
				p = Rules.gain_xp(p, int(op.amount))
			else:
				var res := Rules.learn(p, op.id, charm)
				check(res.ok == bool(op.ok), "sequence learn %s ok" % op.id)
				p = res.progression
			n += 1
			if not same_prog(op.after, p):
				check(false, "sequence op %d %s" % [n, JSON.stringify(op)])
				break
	check(n == 40 * 60, "replayed 2,400 recorded steps")
	return true


func test_refused_purchase_changes_nothing() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 404
	var ids := Rules.menu_order() + ["magic", ""]
	for i in 3000:
		var p := Rules.fresh()
		p.level = rng.randi_range(1, 25)
		p.points = rng.randi_range(0, 2)
		for s in Rules.SKILLS:
			if rng.randf() < 0.5:
				p.skills[s.id] = rng.randi_range(0, int(s.max))
		p.health = rng.randi_range(1, 9)
		var id: String = ids[rng.randi_range(0, ids.size() - 1)]
		var res := Rules.learn(p, id)
		if not res.ok:
			check(same(res.progression, p), "refused %s changed nothing" % id)
			check(res.reason in ["unknown", "locked", "full", "no_points"], "refusal has a reason")
		else:
			check(res.progression.points == p.points - 1 and Rules.rank(res.progression, id) == Rules.rank(p, id) + 1, "a purchase spends 1 point for 1 rank")
	return true


func test_all_ranks_and_order() -> bool:
	# Buying every rank needs 22 points: level 23. Roots first, then children.
	var p := Rules.gain_xp(Rules.fresh(), Rules.total_xp_to_reach(23))
	check(p.level == 23 and p.points == 22, "8,855 XP gives level 23 and 22 points")
	for s in Rules.SKILLS:
		if s.requires != "":
			check(not Rules.learn(p, s.id).ok, "%s refused before %s" % [s.id, s.requires])
	for id in Rules.menu_order():
		for k in int(Rules.node(id).max):
			var res := Rules.learn(p, id)
			check(res.ok, "learn %s rank %d" % [id, k + 1])
			p = res.progression
	check(p.points == 0 and Rules.points_spent(p) == 22, "all 22 ranks bought")
	check(p.health == 5 + 3 + 3, "health 11 after Vapper seikleja 3 and Kindel süda")
	for id in Rules.menu_order():
		check(Rules.refusal(p, id) == "full", "%s is full" % id)
	check(Rules.problems(p).is_empty(), "a complete legal progression has no problems")
	return true


# ---------------------------------------------------------------- effects

func test_effect_health_melee_bow() -> bool:
	for row in rules_golden.max_health:
		var s := {"combat": int(row.combat), "guardian": int(row.guardian)}
		check(Effects.max_health(s, bool(row.charm)) == int(row.hearts) and Rules.max_health(s, bool(row.charm)) == int(row.hearts), "hearts %s" % JSON.stringify(row))
	for row in rules_golden.melee:
		check(Effects.melee_damage({"combat": int(row.combat)}, row.tool, bool(row.gear_axe)) == int(row.damage), "melee %s" % JSON.stringify(row))
	for row in rules_golden.bow:
		var b := Effects.bow({"combat": int(row.combat), "quickdraw": int(row.quickdraw)}, float(row.charge), bool(row.gear_bow))
		check(near(b.power, row.power) and near(b.range, row.range) and near(b.speed, row.speed) and near(b.damage, row.damage), "bow %s" % JSON.stringify(row))
	for row in rules_golden.invulnerable:
		check(Effects.safe_after_hit({"guardian": int(row.guardian)}) == int(row.seconds), "safe after hit, guardian %d" % int(row.guardian))
	return true


func test_effect_costs() -> bool:
	for row in rules_golden.costs:
		var got := Effects.craft_cost(skills_of(row.base), {"craft": int(row.craft)}, bool(row.service))
		check(same(got, skills_of(row.cost)), "cost %s at craft %d" % [row.id, int(row.craft)])
	for row in rules_golden.recipe_summary:
		var cheaper := 0
		var saved := 0
		for c in rules_golden.costs:
			if int(c.craft) == int(row.craft) and not bool(c.service):
				var d := Effects.units(skills_of(c.base)) - Effects.units(Effects.craft_cost(skills_of(c.base), {"craft": int(c.craft)}))
				if d > 0:
					cheaper += 1
					saved += d
		check(cheaper == int(row.cheaper) and saved == int(row.units_saved), "craft %d: %d of 48 recipes cheaper, %d units" % [int(row.craft), int(row.cheaper), int(row.units_saved)])
	for id in Effects.RECIPES:
		var base: Dictionary = {}
		for c in rules_golden.costs:
			if c.id == id and int(c.craft) == 0:
				base = skills_of(c.base)
		check(same(base, Effects.RECIPES[id]), "recipe sample %s copied from model.js" % id)
	# costFor keeps Math.max(1, ...) (game.js:217). Ranks 0 to 3 never reach it, so check it
	# past the cap: at rank 10 the factor is 0 and every amount stays 1.
	check(same(Effects.craft_cost({"wood": 3, "stone": 4}, {"craft": 10}), {"wood": 1, "stone": 1}), "cost floor of 1 per ingredient (unreachable rank 10)")
	return true


func test_effect_gathering() -> bool:
	for row in rules_golden.resources:
		var s := {"gather": int(row.gather), "logger": int(row.logger)}
		var gear: String = "" if row.gear == "none" else row.gear
		check(Effects.resource_hit(row.type, s, gear) == int(row.hit), "hit %s" % JSON.stringify(row))
		check(Effects.hits_to_fell(row.type, s, gear) == int(row.hits_to_fell), "hits to fell %s" % JSON.stringify(row))
		check(Effects.resource_yield(row.type, s) == int(row["yield"]), "yield %s" % JSON.stringify(row))
	for row in rules_golden.stump:
		check(Effects.stump_wood({"logger": int(row.logger)}) == int(row.wood), "stump wood")
	for row in rules_golden.fish:
		check(Effects.fish_per_catch({"angler": int(row.angler)}) == int(row.fish), "fish per catch")
	for row in rules_golden.fuel:
		check(Effects.fuel_seconds_per_wood({"smelter": int(row.smelter)}) == int(row.seconds), "fuel seconds")
		check(Effects.fuel_minutes_text({"smelter": int(row.smelter)}) == int(row.minutes_text), "fuel minutes shown")
	for row in rules_golden.slab:
		check(Effects.slabs_per_smelt({"mason": int(row.mason)}) == int(row.made), "slabs per smelt")
	return true


func test_effect_jump() -> bool:
	for row in rules_golden.jump:
		check(Effects.jump_ceiling(int(row.origin), {"leap": int(row.leap)}) == int(row.jumping), "jump ceiling from %d with Leap %d" % [int(row.origin), int(row.leap)])
	return true


func test_effect_nups() -> bool:
	for row in rules_golden.slowed:
		var got := Effects.nups_slows({"frost": int(row.frost)}, bool(row.friend), bool(row.following), bool(row.same_cave), float(row.distance))
		check(got == bool(row.slowed), "slowed %s" % JSON.stringify(row))
	for row in rules_golden.enemy_speed:
		check(near(Effects.enemy_speed(float(row.base), bool(row.slowed), {"star": int(row.star)}), row.speed), "enemy speed %s" % JSON.stringify(row))
	for row in rules_golden.animal_speed:
		check(near(Effects.animal_speed(row.type, row.intent == "chase", bool(row.slowed)), row.speed), "animal speed %s" % JSON.stringify(row))
	for row in rules_golden.nest:
		var s := {"star": int(row.star), "helper": int(row.helper)}
		check(near(Effects.nest_interval(s), row.interval) and Effects.nest_berries(s) == int(row.per_delivery), "nest %s" % JSON.stringify(row))
		var run := Effects.nest_run(s, 600.0, 60)
		check(run.deliveries == int(row.deliveries_600s_60fps) and run.berries == int(row.berries_600s_60fps), "nest 600 s at 60 fps %s" % JSON.stringify(row))
	for row in rules_golden.nest_place:
		check(Effects.nest_works(bool(row.in_cave), float(row.distance)) == bool(row.works), "nest place %s" % JSON.stringify(row))
	return true


func test_effect_fights() -> bool:
	for row in rules_golden.creature_hp:
		var t: String = "zombie" if row.type == "zombie_case" else row.type
		check(int(Effects.CREATURE_HP[t]) == int(row.hp), "hp of " + t)
	for row in rules_golden.fights:
		var f := Effects.fight(int(row.hp), {"combat": int(row.combat), "quickdraw": int(row.quickdraw)}, bool(row.gear_bow))
		var one = row.one_arrow_charge
		check(f.melee_hits == int(row.melee_hits) and f.full_arrows == int(row.full_arrows) and f.tap_arrows == int(row.tap_arrows), "fight counts %s" % JSON.stringify(row))
		check((one == null and f.one_arrow_charge < 0) or (one != null and near(f.one_arrow_charge, one)), "one-arrow charge %s" % JSON.stringify(row))
	return true


## Found in 0.6: Täheleiutaja ranks change zombies, bats, skeletons and trolls near Nups,
## but animals stay at a fixed 0.45 whatever the rank.
func test_star_rank_and_animals() -> bool:
	var speeds := []
	for star in range(0, 4):
		speeds.append(Effects.enemy_speed(23.0, true, {"star": star}))
	check(speeds[0] > speeds[1] and speeds[1] > speeds[2] and speeds[2] > speeds[3], "zombies slow more with each rank")
	check(near(speeds[3], 8.28), "zombie at rank 3: 8.28 px/s")
	var p0 := Effects.probe({"star": 0})
	var p3 := Effects.probe({"star": 3})
	check(p0.wolf_speed_near_nups == p3.wolf_speed_near_nups and near(p3.wolf_speed_near_nups, 32.85), "a chasing wolf near Nups runs 32.85 px/s at every rank")
	return true


# ---------------------------------------------------------------- menu

func test_menu_moves() -> bool:
	var dirs := {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}
	var layout := {}
	for k in menu_golden.layout:
		var r: Dictionary = menu_golden.layout[k]
		layout[k] = {"cx": int(r.cx), "cy": int(r.cy), "w": int(r.w), "h": int(r.h)}
	check(same(layout, Rules.LAYOUT_1920), "default layout is the recorded 1920 × 1080 layout")
	for mv in menu_golden.moves:
		var d: Vector2i = dirs[mv.dir]
		check(Rules.move_focus(mv.from, d.x, d.y) == mv.to, "%s %s goes to %s" % [mv.from, mv.dir, mv.to])
	check(Rules.first_focus() == menu_golden.first_open.focused, "first open focuses %s" % menu_golden.first_open.focused)
	# Another layout: one column, everything stacked. Left and right go nowhere.
	var col := {}
	var y := 0
	for id in Rules.menu_order():
		col[id] = {"cx": 100, "cy": y, "w": 200, "h": 100}
		y += 120
	check(Rules.move_focus("craft", 1, 0, col) == "craft" and Rules.move_focus("craft", 0, 1, col) == "mason", "injected one-column layout: right stays, down goes to the first child")
	# The browser skips a sibling whose top is 8 px or less away (game.js moveMenu: dy*(r.top-a.top)>8).
	var near: Dictionary = Rules.LAYOUT_1920.duplicate(true)
	near["angler"] = {"cx": 872, "cy": 602 + 8, "w": 306, "h": 123}
	check(Rules.move_focus("logger", 0, 1, near) == "leap", "sibling 8 px lower is skipped on down")
	check(Rules.move_focus("angler", 0, -1, near) == "gather", "sibling 8 px higher is skipped on up, focus goes to the root")
	near["angler"] = {"cx": 872, "cy": 602 + 9, "w": 306, "h": 123}
	check(Rules.move_focus("logger", 0, 1, near) == "angler", "sibling 9 px lower is taken on down")
	# Left and right score forward + side * 2.8 (game.js moveMenu). With weight 1 the near-diagonal card would win.
	var wide := {
		"combat": {"cx": 0, "cy": 0, "w": 100, "h": 100},
		"craft": {"cx": 100, "cy": 50, "w": 100, "h": 100},
		"gather": {"cx": 200, "cy": 0, "w": 100, "h": 100},
	}
	check(Rules.move_focus("combat", 1, 0, wide) == "gather", "right: 200 px straight ahead (score 200) beats 100 px ahead and 50 px down (score 240)")
	return true


func test_menu_panels() -> bool:
	for row in menu_golden.panels:
		var g: Dictionary = row
		var p := _panel_state(g.state)
		var pn := Rules.panel(p, g.id, g.lang)
		var tag := "%s %s %s" % [g.lang, g.state, g.id]
		check(pn.branch == g.branch, tag + " branch")
		check(pn.name == g.name, tag + " name")
		check(pn.description == g.description, tag + " description")
		check(pn.rank == g.rank, tag + " rank")
		check(pn.status == g.status, tag + " status: " + str(g.status))
		check(pn.button == g.button and pn.button_disabled == bool(g.button_disabled), tag + " button")
		check(pn.node_rank == g.node_rank, tag + " node mark " + str(g.node_rank))
		check(pn.card == g.card, tag + " node classes " + str(g.card))
		check(pn.points_line == g.points_line and pn.eyebrow == g.eyebrow and pn.title == g.title, tag + " header")
	return true


func _panel_state(name: String) -> Dictionary:
	var patch: Dictionary = {
		"one_point": {"level": 2, "points": 1, "skills": {}},
		"no_points": {"level": 2, "points": 0, "skills": {}},
		"roots_two_points": {"level": 6, "points": 2, "skills": {"combat": 1, "craft": 1, "gather": 1, "star": 1}},
		"full_mix": {"level": 9, "points": 1, "skills": {"combat": 3, "quickdraw": 1, "craft": 1, "gather": 2, "leap": 2, "star": 0}},
	}[name]
	var p := Rules.fresh()
	p.level = patch.level
	p.points = patch.points
	for k in patch.skills:
		p.skills[k] = patch.skills[k]
	p.health = Rules.max_health(p.skills)
	return p


func test_menu_purchases() -> bool:
	# The recorded run (fixtures/browser_menu.cjs): level 4 with 3 points. Enter on locked
	# Täpsuslask, Enter on Vapper seikleja, pad down, pad A, pad down and A on Kindel süda,
	# pad A with 0 points, Escape. Then a second save: Enter on a full root, Space on Nutikas meister.
	var steps: Array = menu_golden.purchases
	var p := Rules.fresh()
	p.level = 4
	p.points = 3
	var focus := Rules.first_focus()
	check(steps[0].focused == focus and same_prog(steps[0].saved, p), "opened on Vapper seikleja with the seeded save")
	var script := [
		[1, [["focus", "quickdraw"], ["learn"]]],
		[2, [["focus", "combat"], ["learn"]]],
		[3, [["move", 0, 1]]],
		[4, [["learn"]]],
		[5, [["move", 0, 1], ["learn"]]],
		[6, [["learn"]]],
	]
	for step in script:
		for s in step[1]:
			match s[0]:
				"focus":
					focus = s[1]
				"move":
					focus = Rules.move_focus(focus, s[1], s[2])
				"learn":
					p = Rules.learn(p, focus).progression
		var g: Dictionary = steps[step[0]]
		check(focus == g.focused, "%s: focus %s" % [g.label, g.focused])
		check(same_prog(g.saved, p), "%s: saved progression" % g.label)
		for id in g.ranks:
			check(Rules.node_rank_text(p, id) == g.ranks[id], "%s: node %s shows %s" % [g.label, id, g.ranks[id]])
		check(Rules.panel(p, focus).points_line == g.points_line, "%s: points line" % g.label)
	check(steps[2].toast == Rules.TEXT.et.learned, "learning shows " + Rules.TEXT.et.learned)
	check(steps[6].toast == steps[5].toast, "a refused press leaves the toast as it was")
	check(same_prog(steps[7].saved, p), "Escape keeps the save")
	# Hearts behind the open menu: 0.6 keeps showing 5 until the menu closes (finding).
	check(steps[5].hearts.count("♥") == 5 and steps[7].hearts.count("♥") == 9, "HUD hearts show 5 while the menu is open and 9 after Escape")
	var q := Rules.fresh()
	q.level = 9
	q.points = 2
	q.skills.combat = 3
	q.health = Rules.max_health(q.skills)
	q = Rules.learn(q, "combat").progression
	check(same_prog(steps[8].saved, q), "Enter on a full skill changes nothing")
	q = Rules.learn(q, "craft").progression
	check(same_prog(steps[9].saved, q), "Space learns like Enter")
	for id in steps[9].ranks:
		check(Rules.node_rank_text(q, id) == steps[9].ranks[id], "after Space: node %s shows %s" % [id, steps[9].ranks[id]])
	return true


func test_menu_hold_and_stick() -> bool:
	var dirs := {"up": Vector2i(0, -1), "down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0)}
	for h in menu_golden.hold:
		var d: Vector2i = dirs[h.dir]
		var focus: String = h.from
		var path := []
		for i in Rules.repeat_count(int(h.held_ms)):
			var next := Rules.move_focus(focus, d.x, d.y)
			if next != focus:
				path.append(next)
			focus = next
		check(same(path, h.path), "hold %s %s for %d ms: %s" % [h.from, h.dir, int(h.held_ms), str(h.path)])
		check(focus == h.focused, "hold ends on " + h.focused)
	check(Rules.repeat_count(0) == 1 and Rules.repeat_count(259) == 1 and Rules.repeat_count(260) == 2 and Rules.repeat_count(344) == 2 and Rules.repeat_count(345) == 3, "repeat at 0, 260, 345 ms")
	check(Rules.stick_direction(0.40, 0.0) == Vector2i.ZERO and Rules.stick_direction(0.41, 0.0) == Vector2i(1, 0), "stick needs more than 0.40")
	check(Rules.stick_direction(0.5, -0.5) == Vector2i(0, -1), "a diagonal tie goes vertical")
	check(Rules.stick_direction(-0.9, 0.3) == Vector2i(-1, 0), "the larger axis wins")
	return true


func test_menu_reopen() -> bool:
	check(menu_golden.reopen[0].focused == "angler" and Rules.first_focus("angler") == "angler", "tab change and back keeps Kalameister")
	check(menu_golden.reopen[1].focused == "frost" and Rules.first_focus("frost") == "frost", "closing and reopening keeps Täheudu")
	check(menu_golden.reopen[2].kind == "bag", "K opens the bag tab in 0.6")
	check(Rules.first_focus("nonsense") == "combat" and Rules.first_focus() == "combat", "no remembered node: Vapper seikleja")
	return true


# ---------------------------------------------------------------- trace

const CHANGES := {
	"combat": ["hearts", "melee_damage", "zombie_hits", "wolf_hits", "bow_full_damage", "bow_tap_damage", "wolf_one_arrow_charge_s"],
	"quickdraw": ["bow_full_charge_s", "bow_full_damage", "bow_tap_damage", "wolf_one_arrow_charge_s"],
	"guardian": ["hearts", "safe_after_hit_s"],
	"craft": ["cost_bag", "cost_furnace", "cost_boat"],
	"mason": ["slabs_per_smelt"],
	"smelter": ["fuel_s_per_wood"],
	"gather": ["tree_hits", "tree_wood", "stone_hits", "stone_yield", "berries_yield", "ore_yield"],
	"logger": ["tree_wood", "stump_wood"],
	"angler": ["fish_per_catch"],
	"leap": ["jump_ceiling_from_0"],
	"star": ["zombie_speed_near_nups", "nest_interval_s", "nest_berries_10min"],
	"frost": ["slow_radius"],
	"helper": ["nest_berries", "nest_berries_10min"],
}


func test_trace_each_skill() -> bool:
	for id in Rules.menu_order():
		var n := Rules.node(id)
		var before := {"combat": 0, "craft": 0, "gather": 0, "star": 0}
		if n.requires != "":
			before[n.requires] = 1
		var after := before.duplicate()
		after[id] = int(after.get(id, 0)) + 1
		var tr := Effects.trace(before, after)
		var keys := tr.map(func(x): return x.probe)
		check(same(keys, CHANGES[id]), "%s rank 1 changes %s, got %s" % [id, str(CHANGES[id]), str(keys)])
	# Measured examples a PC run can repeat.
	var b0 := Effects.probe({})
	var g1 := Effects.probe({"gather": 1})
	check(b0.tree_hits == 3 and g1.tree_hits == 2 and b0.tree_wood == 5 and g1.tree_wood == 6, "Metsa sõber 1: a tree falls in 2 hits instead of 3 and gives 6 wood instead of 5")
	var l1 := Effects.probe({"gather": 1, "logger": 1})
	check(l1.tree_wood == 8 and l1.stump_wood == 3, "Puuraidur: 8 wood a tree, 3 a stump")
	var q1 := Effects.probe({"combat": 1, "quickdraw": 1})
	var c1 := Effects.probe({"combat": 1})
	check(near(c1.wolf_one_arrow_charge_s, 0.8) and near(q1.wolf_one_arrow_charge_s, 0.26), "wolf in one arrow: 0.8 s hold, 0.26 s with Täpsuslask")
	check(c1.zombie_hits == 1 and b0.zombie_hits == 2, "Vapper seikleja 1: a zombie falls in 1 hit instead of 2")
	var cr1 := Effects.probe({"craft": 1})
	check(b0.cost_axe == cr1.cost_axe and cr1.cost_bag == b0.cost_bag - 1 and cr1.cost_boat == b0.cost_boat - 2, "Nutikas meister 1: axe unchanged, bag −1, boat −2")
	var s1 := Effects.probe({"star": 1})
	check(near(s1.nest_interval_s, 35.0 / 1.5) and s1.nest_berries_10min == 50 and b0.nest_berries_10min == 34, "Täheleiutaja 1: nest berries in 10 minutes 34 to 50 at 60 fps")
	check(Effects.probe({"gather": 1, "leap": 2}).jump_ceiling_from_0 == 3, "Kõrge hüpe 2: a jump from level 0 may land on level 3")
	return true


func test_needs_before_effect() -> bool:
	var empty := {}
	var at_once := []
	var waiting := []
	for id in Rules.menu_order():
		if Effects.needs(id, empty).is_empty():
			at_once.append(id)
		else:
			waiting.append(id)
	check(same(at_once, ["combat", "guardian", "craft", "gather", "logger", "leap"]), "on an empty start these work at once: " + str(at_once))
	check(same(waiting, ["quickdraw", "mason", "smelter", "angler", "star", "frost", "helper"]), "these need something first: " + str(waiting))
	var all := {"bow": true, "rod": true, "furnace": true, "fire": true, "nups": true, "nups_following": true, "nest": true}
	for id in Rules.menu_order():
		if id != "helper":
			check(Effects.needs(id, all).is_empty(), id + " works with everything owned and Nups following")
	check(Effects.needs("helper", all) == ["nups_waiting"], "Usin abiline needs Nups to wait, not follow")
	check(Effects.needs("frost", {"nups": true, "nest": true}) == ["nups_following"], "Täheudu needs Nups following")
	check(Effects.needs("smelter", {"fire": true}).is_empty(), "a fire is enough for Ahjumeister")
	return true


# ---------------------------------------------------------------- checkpoint

func test_checkpoint_round_trip() -> bool:
	for seq in rules_golden.purchase_sequences:
		var p := Rules.fresh()
		for op in seq.ops:
			p = prog_from(op.after)
		var text := JSON.stringify(Rules.to_checkpoint(p))
		var back := Rules.from_checkpoint(JSON.parse_string(text))
		check(same(back, p), "JSON round trip keeps the progression")
		check(typeof(back.level) == TYPE_INT and typeof(back.skills.combat) == TYPE_INT, "numbers come back as int")
	return true


func test_checkpoint_resume_equals_uninterrupted() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var ids := Rules.menu_order()
	for run in 200:
		var ops := []
		for i in 40:
			ops.append(["xp", [2, 4, 8, 10, 20, 35, 55][rng.randi_range(0, 6)]] if rng.randf() < 0.4 else ["learn", ids[rng.randi_range(0, 12)]])
		var cut := rng.randi_range(0, 40)
		var a := Rules.fresh()
		var b := Rules.fresh()
		for i in ops.size():
			a = Rules.gain_xp(a, ops[i][1]) if ops[i][0] == "xp" else Rules.learn(a, ops[i][1]).progression
			b = Rules.gain_xp(b, ops[i][1]) if ops[i][0] == "xp" else Rules.learn(b, ops[i][1]).progression
			if i == cut:
				b = Rules.from_checkpoint(JSON.parse_string(JSON.stringify(Rules.to_checkpoint(b))))
		check(same(a, b), "save and load at step %d changes nothing later" % cut)
		check(Rules.problems(a).is_empty(), "a played progression has no problems")
	return true


func test_checkpoint_old_and_odd() -> bool:
	# An old save with only the four roots and nothing learned below them.
	var old := Rules.from_checkpoint({"level": 3, "xp": 12, "points": 2, "health": 5, "skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0}})
	check(Rules.rank(old, "leap") == 0 and Rules.can_learn(old, "gather") and not Rules.can_learn(old, "leap"), "missing children count as 0")
	# A save without skills at all gets the fresh roots, like game.js:38.
	var bare := Rules.from_checkpoint({"level": 2, "xp": 0, "points": 1, "health": 5})
	check(same(bare.skills, Rules.fresh().skills), "no skills key: fresh roots")
	# Unknown ids are kept and ignored, as the browser merge keeps them.
	var odd := Rules.from_checkpoint({"level": 2, "xp": 0, "points": 1, "health": 5, "skills": {"magic": 2}})
	check(odd.skills.has("magic") and Rules.ranks(odd).size() == 13, "unknown key kept, not a skill")
	# Values no play reaches load as they are and are listed.
	var bad := Rules.from_checkpoint({"level": 2, "xp": 90, "points": 5, "health": 5, "skills": {"combat": 4, "leap": 1}})
	var pr := Rules.problems(bad)
	check(bad.skills.combat == 4, "loaded without repair")
	check("xp outside 0 to 69" in pr and "combat rank 4 outside 0 to 3" in pr and "leap learned without gather" in pr and "more points than levels" in pr, "problems listed: " + str(pr))
	return true


func test_reset_and_death() -> bool:
	var p := Rules.gain_xp(Rules.fresh(), 105)
	p = Rules.learn(p, "combat").progression
	p = Rules.learn(p, "guardian").progression
	p.health = 1
	var d := Rules.after_death(p)
	check(d.level == p.level and d.points == p.points and same(d.skills, p.skills), "death keeps level, points and skills")
	check(d.health == 9, "death restores health to the maximum, 9 with Vapper seikleja 1 and Kindel süda")
	check(same(Rules.fresh(), {"level": 1, "xp": 0, "points": 0, "health": 5, "skills": {"combat": 0, "craft": 0, "gather": 0, "star": 0}}), "a new game starts from level 1 with no points")
	var names := Rules.new().get_method_list().map(func(m): return m.name)
	check(not names.has("refund") and not names.has("respec") and names.has("learn"), "0.6 has no refund or respec")
	return true


# ---------------------------------------------------------------- scene

func _scene() -> Node:
	var s: Node = DemoScene.instantiate()
	root.add_child(s)
	return s


func _key(s: Node, code: int, pressed := true) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = pressed
	s.handle_event(e)


func _tap_key(s: Node, code: int) -> void:
	_key(s, code, true)
	_key(s, code, false)


func _pad(s: Node, button: int, pressed := true) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = button
	e.pressed = pressed
	s.handle_event(e)


func _tap_pad(s: Node, button: int) -> void:
	_pad(s, button, true)
	_pad(s, button, false)


func test_scene_learn_keyboard_and_pad() -> bool:
	var a := _scene()
	var b := _scene()
	a.trial.load_start("one_point")
	b.trial.load_start("one_point")
	_tap_key(a, KEY_ENTER)
	_tap_pad(b, JOY_BUTTON_A)
	check(same(a.trial.progression, b.trial.progression), "Enter and pad A learn the same")
	check(Rules.rank(a.trial.progression, "combat") == 1 and a.trial.progression.points == 0, "learned Vapper seikleja with the one point")
	check(a.trial.toast == Rules.TEXT.et.learned, "toast " + Rules.TEXT.et.learned)
	var before: Dictionary = a.trial.progression.duplicate(true)
	_tap_key(a, KEY_ENTER)
	check(a.trial.toast == Rules.TEXT.et.learned, "a refused press leaves the toast as it was")
	check(same(before, a.trial.progression) and a.trial.last_refusal == "no_points", "a refused press changes nothing and says why")
	# Holding the button repeats nothing: only a fresh press learns.
	var c := _scene()
	c.trial.load_start("all_roots")
	_pad(c, JOY_BUTTON_A, true)
	_pad(c, JOY_BUTTON_A, true)
	_pad(c, JOY_BUTTON_A, false)
	check(Rules.rank(c.trial.progression, "combat") == 2, "a held A learns once")
	_tap_key(c, KEY_SPACE)
	check(Rules.rank(c.trial.progression, "combat") == 3, "Space learns like Enter")
	for s in [a, b, c]:
		s.queue_free()
	return true


func test_scene_focus_moves() -> bool:
	var s := _scene()
	s.trial.load_start("one_point")
	check(s.trial.focus == "combat", "opens on Vapper seikleja")
	var keys := {"up": KEY_UP, "down": KEY_DOWN, "left": KEY_LEFT, "right": KEY_RIGHT}
	var pads := {"up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN, "left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT}
	for mv in menu_golden.moves:
		s.trial.focus = mv.from
		_tap_key(s, keys[mv.dir])
		check(s.trial.focus == mv.to, "key %s from %s" % [mv.dir, mv.from])
		s.trial.focus = mv.from
		_tap_pad(s, pads[mv.dir])
		check(s.trial.focus == mv.to, "D-pad %s from %s" % [mv.dir, mv.from])
	# WASD moves too (game.js:529).
	s.trial.focus = "combat"
	_tap_key(s, KEY_S)
	check(s.trial.focus == "quickdraw", "S moves down")
	s.queue_free()
	return true


func test_scene_pad_repeat() -> bool:
	var s := _scene()
	s.trial.load_start("one_point")
	s.trial.focus = "gather"
	_pad(s, JOY_BUTTON_DPAD_DOWN, true)
	s.tick(0.0)
	check(s.trial.focus == "logger", "first move at once")
	s.tick(0.25)
	check(s.trial.focus == "logger", "no repeat before 260 ms")
	s.tick(0.02)
	check(s.trial.focus == "angler", "repeat at 260 ms")
	s.tick(0.09)
	check(s.trial.focus == "leap", "next repeat 85 ms later")
	_pad(s, JOY_BUTTON_DPAD_DOWN, false)
	s.tick(0.5)
	check(s.trial.focus == "leap", "release stops")
	# Left stick past 0.40.
	s.trial.focus = "combat"
	s.stick(Vector2(0.3, 0.0))
	s.tick(0.0)
	check(s.trial.focus == "combat", "stick 0.30 does nothing")
	s.stick(Vector2(0.9, 0.2))
	s.tick(0.0)
	check(s.trial.focus == "craft", "stick right moves right")
	s.stick(Vector2.ZERO)
	s.tick(0.0)
	s.queue_free()
	return true


func test_scene_trials() -> bool:
	var s := _scene()
	s.trial.load_start("fresh")
	s.trial.focus = "gather"
	# The practice tree: 3 hits fell it for 5 wood and 10 XP; one more hit takes the stump
	# for 2 wood and 4 XP (game.js:350-352).
	for i in 3:
		_tap_key(s, KEY_X)
	check(s.trial.stock.wood == 5 and s.trial.progression.xp == 10, "3 hits fell the tree: 5 wood and 10 XP")
	check(s.trial.toast == "+5 puit", "the felling toast: +5 puit")
	_tap_key(s, KEY_X)
	check(s.trial.stock.wood == 7 and s.trial.progression.xp == 14, "the stump: 2 wood and 4 XP")
	for i in 7:
		_tap_key(s, KEY_X)
	check(s.trial.progression.level == 2 and s.trial.progression.xp == 3 and s.trial.progression.points == 1, "three trees and two stumps: level 2, 3 XP, 1 point")
	check(s.trial.toast == "+5 puit" + Rules.TEXT.et.new_point, "the felling toast names the new point")
	_tap_key(s, KEY_ENTER)
	check(Rules.rank(s.trial.progression, "gather") == 1, "learned Metsa sõber")
	_tap_key(s, KEY_X)
	check(s.trial.stock.wood == 21, "stump after the third tree: 2 wood")
	for i in 2:
		_tap_key(s, KEY_X)
	check(s.trial.stock.wood == 27 and s.trial.tree_is_stump, "with Metsa sõber 1 the next tree falls in 2 hits and gives 6 wood")
	# A skill whose effect needs something first says so and changes nothing.
	s.trial.focus = "quickdraw"
	var before: Dictionary = s.trial.progression.duplicate(true)
	_tap_key(s, KEY_X)
	check(s.trial.last_trial.get("needs", []) == ["bow"] and same(before, s.trial.progression), "Täpsuslask without a bow: needs a bow")
	s.trial.set_context("tools")
	_tap_key(s, KEY_X)
	check(not s.trial.last_trial.has("needs") and s.trial.last_trial.kind == "wolf_arrow", "with a bow the arrow trial runs")
	check(near(s.trial.last_trial.damage, 4.0) and s.trial.last_trial.dropped == true, "a full 1.2 s arrow at rank 0 deals 4 and drops the 4 hp wolf")
	# Nups at the nest for 60 s.
	s.trial.set_context("nups_nest")
	s.trial.focus = "helper"
	_tap_key(s, KEY_X)
	var run := Effects.nest_run(s.trial.progression.skills, 60.0)
	check(s.trial.last_trial.kind == "nest" and s.trial.last_trial.berries == run.berries and s.trial.stock.berries == run.berries, "a minute at the nest: %d berries" % run.berries)
	# A fish with Kalameister needs the rod; the tools context has it.
	s.trial.set_context("tools")
	s.trial.focus = "angler"
	_tap_key(s, KEY_X)
	check(s.trial.stock.fish == 1, "one fish without Kalameister")
	check(s.trial.lines.size() > 0 and s.trial.lines.size() <= Trial.LOG_LINES, "the log keeps at most %d lines" % Trial.LOG_LINES)
	s.queue_free()
	return true


func test_scene_checkpoint() -> bool:
	var s := _scene()
	s.trial.load_start("all_roots")
	_tap_key(s, KEY_ENTER)
	var saved: Dictionary = s.trial.progression.duplicate(true)
	_tap_key(s, KEY_F5)
	_tap_key(s, KEY_DOWN)
	_tap_key(s, KEY_ENTER)
	check(not same(saved, s.trial.progression), "learned after saving")
	_tap_key(s, KEY_F9)
	check(same(saved, s.trial.progression), "F9 loads the in-memory checkpoint")
	_tap_pad(s, JOY_BUTTON_LEFT_SHOULDER)
	_tap_key(s, KEY_BACKSPACE)
	check(same(s.trial.progression, Rules.fresh()), "Backspace starts a new game")
	_tap_pad(s, JOY_BUTTON_RIGHT_SHOULDER)
	check(same(saved, s.trial.progression), "pad RB loads what pad LB saved")
	check(s.trial.checkpoint_text.begins_with("{"), "the checkpoint is kept as JSON text in memory")
	s.queue_free()
	return true


func test_scene_controls() -> bool:
	var s := _scene()
	s.trial.load_start("one_point")
	var lang0: String = s.trial.lang
	_tap_key(s, KEY_L)
	check(s.trial.lang != lang0, "L switches language")
	_tap_pad(s, JOY_BUTTON_BACK)
	check(s.trial.lang == lang0, "pad Back switches back")
	var ctx0: String = s.trial.context_name
	_tap_key(s, KEY_C)
	check(s.trial.context_name != ctx0, "C changes the trial context")
	_tap_pad(s, JOY_BUTTON_Y)
	var xp0: int = s.trial.progression.xp
	var lv0: int = s.trial.progression.level
	_tap_key(s, KEY_P)
	check(s.trial.progression.xp != xp0 or s.trial.progression.level != lv0, "P adds demo XP")
	var focus0: String = s.trial.focus
	_tap_pad(s, JOY_BUTTON_X)
	check(s.trial.last_trial.get("kind", "") == "wolf_melee", "pad X runs the trial")
	_key(s, KEY_DOWN, true)
	_key(s, KEY_DOWN, true)
	_key(s, KEY_DOWN, false)
	check(s.trial.focus == Rules.move_focus(focus0, 0, 1), "a held key moves once per press (game.js:528 ignores key repeat)")
	var start0: String = s.trial.start_name
	_tap_pad(s, JOY_BUTTON_START)
	check(s.trial.start_name != start0, "pad Start steps to the next start preset")
	_tap_key(s, KEY_4)
	check(s.trial.progression.level == 23 and Rules.points_spent(s.trial.progression) == 22, "4 loads every rank")
	var rt := InputEventJoypadMotion.new()
	rt.axis = JOY_AXIS_TRIGGER_RIGHT
	rt.axis_value = 1.0
	var xp_rt: int = s.trial.progression.xp
	s.handle_event(rt)
	s.handle_event(rt)
	check(s.trial.progression.xp == xp_rt + 35, "RT pressed and held gives +35 XP once")
	rt.axis_value = 0.0
	s.handle_event(rt)
	s.queue_free()
	return true


func test_demo_text_complete() -> bool:
	var et: Dictionary = DemoText.TEXT.et
	for lang in ["et", "en"]:
		var t: Dictionary = DemoText.TEXT[lang]
		for k in et:
			check(t.has(k), "%s has %s" % [lang, k])
			if et[k] is Dictionary:
				for k2 in et[k]:
					check(t[k].has(k2) and String(t[k][k2]) != "", "%s has %s.%s" % [lang, k, k2])
		for k in Trial.CONTEXT_ORDER:
			check(t.contexts.has(k) and Trial.CONTEXTS.has(k), "%s names context %s" % [lang, k])
		for k in Trial.START_ORDER:
			check(t.starts.has(k) and Trial.STARTS.has(k), "%s names start %s" % [lang, k])
		for k in Effects.probe({}):
			check(t.probes.has(k), "%s names probe %s" % [lang, k])
		for k in ["bow", "rod", "furnace", "fire_or_furnace", "nups", "nups_following", "nups_following_or_nest", "nest", "nups_waiting"]:
			check(t.needs.has(k), "%s names need %s" % [lang, k])
		for id in Trial.TRIAL:
			check(t.trial.has(Trial.TRIAL[id]), "%s has trial text for %s" % [lang, id])
	check(Trial.TRIAL.size() == 13, "every skill has a trial")
	# Every trial runs in every context without a script error.
	var c = Trial.new()
	for start in Trial.START_ORDER:
		for context in Trial.CONTEXT_ORDER:
			for lang in ["et", "en"]:
				c.load_start(start)
				c.lang = lang
				c.set_context(context)
				for id in Rules.menu_order():
					c.focus = id
					c.trial()
					c.focus_trace()
					check(c.last_trial.has("kind"), "%s %s %s %s ran" % [start, context, lang, id])
	return true


## Codex's local PC observations at 357b3c0 (FABLE_NEXT_CHECK.md, 19 Dec), replayed with the
## 0.6 rule. Each check is the browser answer for the same steps.
func test_codex_pc_results() -> bool:
	# Greeting Nups gives 6 star metal and 35 XP (game.js:391): the first level at 35 XP.
	var p := Rules.gain_xp(Rules.fresh(), 35)
	check(int(p.level) == 2 and int(p.xp) == 0 and int(p.points) == 1, "greeting Nups: level 2 at 35 XP")
	# Enemy factor near Nups (game.js:475): 0.52 at Täheleiutaja 1, 0.36 at 3. Animals stay 0.45 (:645).
	check(near(Effects.enemy_speed(1.0, true, {"star": 1}), 0.52) and near(Effects.enemy_speed(1.0, true, {"star": 3}), 0.36), "enemy factor 0.52 at rank 1 and 0.36 at rank 3")
	check(near(Effects.animal_speed("wolf", true, true) / 73.0, 0.45) and near(Effects.animal_speed("deer", true, true) / 55.0, 0.45), "animals near Nups stay at 0.45")
	# A probe 4 tiles away is 128 px: outside 100 px, inside 160 px with Täheudu (game.js:474).
	check(not Effects.nups_slows({}, true, true, true, 128.0) and Effects.nups_slows({"frost": 1}, true, true, true, 128.0), "4 tiles: outside before Täheudu, inside after")
	check(Rules.total_ranks() == 22, "22 points fill all 13 skills")
	# Angler run: catches at 8 XP (game.js:511); Salty takes 3 fish and gives 35 XP (model.js:174, :179).
	var q := Rules.fresh()
	var fish := 0
	for i in 3:
		fish += Effects.fish_per_catch(q.skills)
		q = Rules.gain_xp(q, 8)
	fish -= 3
	q = Rules.gain_xp(q, 35)
	check(int(q.level) == 2 and int(q.xp) == 24 and int(q.points) == 1 and fish == 0, "3 catches and Salty: level 2, 24 XP, 1 point")
	for i in 6:
		fish += Effects.fish_per_catch(q.skills)
		q = Rules.gain_xp(q, 8)
	check(int(q.level) == 3 and int(q.xp) == 2 and int(q.points) == 2 and fish == 6, "6 more catches: level 3, 2 XP, 2 points")
	q = Rules.learn(q, "gather").progression
	q = Rules.learn(q, "angler").progression
	fish += Effects.fish_per_catch(q.skills)
	q = Rules.gain_xp(q, 8)
	check(int(q.level) == 3 and int(q.xp) == 10 and int(q.points) == 0 and fish == 8, "Metsa sõber, Kalameister and one catch: 8 fish, level 3, 10 XP")
	return true
