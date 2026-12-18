extends SceneTree
## GAME-004B headless tests. From gameplay/GAME-004B run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Policy := preload("res://target_policy.gd")
const CaseWorld := preload("res://fixtures/case_world.gd")
const Maps := preload("res://fixtures/maps.gd")
const DemoScene := preload("res://demo/target_demo.tscn")
const DemoText := preload("res://demo/target_demo.gd")

const TESTS := [
	"test_module_contract",
	"test_golden_replay",
	"test_golden_covers_brief",
	"test_ranges_every_kind",
	"test_score_terms",
	"test_stable_ties_many",
	"test_lock_boundary_exact",
	"test_lock_identity",
	"test_home_door_never_held",
	"test_empty_resets_lock",
	"test_boat_and_room_leave_lock",
	"test_ignored_presses_leave_lock",
	"test_fresh_check_at_press",
	"test_shared_answer_random",
	"test_x_order",
	"test_prompt_order",
	"test_strings_et_en",
	"test_scene_maps_match_module",
	"test_scene_e_equals_pad_a",
	"test_scene_x_while_prompt_shows_nups",
	"test_scene_press_edges",
	"test_scene_fresh_check_at_press",
	"test_scene_lock_band",
	"test_scene_x_order",
	"test_scene_cooldown_and_stump",
	"test_scene_prompt_modes",
	"test_scene_bow_space_and_pad_x",
	"test_scene_controls",
	"test_demo_text_complete",
]

var _checks := 0
var _failures := 0
var _current := ""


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
	print("GAME-004B: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func flat0(_x: float, _y: float) -> int:
	return 0


func golden() -> Dictionary:
	var f := FileAccess.open("res://fixtures/browser_golden.json", FileAccess.READ)
	return JSON.parse_string(f.get_as_text())


func view(t) -> Variant:
	if t == null:
		return null
	return {"kind": t.kind, "id": t.id, "x": t.x, "y": t.y}


func snap(sources: Array, extra := {}) -> Dictionary:
	var s := {"place": "outside", "cave_kind": "forest", "in_boat": false, "player_x": 640.0, "player_y": 640.0,
		"aim_x": 1.0, "aim_y": 0.0, "tool": "axe", "owned_tools": ["axe", "pickaxe"], "world_age": 100.0,
		"sources": sources, "walls": [], "creatures": []}
	for k in extra:
		s[k] = extra[k]
	return s


func src(kind: String, id: String, x: float, y: float, extra := {}) -> Dictionary:
	var s := {"kind": kind, "id": id, "x": x, "y": y}
	for k in extra:
		s[k] = extra[k]
	return s


func ready_ui(extra := {}) -> Dictionary:
	var u := {"started": true, "paused": false, "death": false, "cooldown": 0.0, "build": false, "pad": false,
		"fishing": false, "charge_power": -1.0, "rod_shore": false, "cliff_hint": false}
	for k in extra:
		u[k] = extra[k]
	return u


# ---------- tests ----------

func test_module_contract() -> bool:
	var text := FileAccess.get_file_as_string("res://target_policy.gd")
	check(text.begins_with("extends RefCounted"), "module is a RefCounted with static functions")
	for word in ["Input", "Node", "get_tree", "Time.", "OS.", "FileAccess", "randf", "randi", "_process", "KEY_", "JOY_"]:
		check(not _code(text).contains(word), "module code does not use %s" % word)
	for kind in Policy.RANGE:
		check(Policy.ACTION.has(kind), "every kind has an A / E action: %s" % kind)
	var grouped := {}
	for place in Policy.GROUPS:
		for group in Policy.GROUPS[place]:
			for kind in group:
				grouped[kind] = true
	for kind in Policy.RANGE:
		check(grouped.has(kind), "every kind sits in a group: %s" % kind)
	return true


func _code(text: String) -> String:
	var out := PackedStringArray()
	for line in text.split("\n"):
		var at := line.find("#")
		out.append(line if at < 0 else line.substr(0, at))
	return "\n".join(out)


## Every answer the browser gave in browser_golden.json, asked again of target_policy.gd.
func test_golden_replay() -> bool:
	var g := golden()
	check(g.cases.size() >= 20, "golden file has the cases")
	var answers := 0
	for c in g.cases:
		var world = CaseWorld.new(c.world)
		var lock = null
		var height := Callable(world, "height_at")
		for i in c.steps.size():
			var step: Dictionary = c.steps[i]
			var at := "%s step %d" % [c.id, i]
			if step.op == "prompt":
				var s: Dictionary = world.snapshot()
				var r := Policy.resolve(s, lock, height)
				lock = r.lock
				var e: Dictionary = step.expect
				check(same(view(r.target), _view_expect(e.target)), "%s: target %s, browser %s" % [at, view(r.target), _view_expect(e.target)])
				if e.target != null and r.target != null:
					check(r.target.label_et == e.target.label_et and r.target.label_en == e.target.label_en, "%s: labels %s / %s" % [at, r.target.label_et, r.target.label_en])
					if e.target.d != null:
						check(absf(float(r.target.d) - float(e.target.d)) <= 1e-9, "%s: distance" % at)
				check(same(lock, e.lock), "%s: lock %s, browser %s" % [at, lock, e.lock])
				var u: Dictionary = world.ui()
				check(Policy.prompt("et", u, s.tool, r.target) == e.prompt_et, "%s: prompt et %s" % [at, Policy.prompt("et", u, s.tool, r.target)])
				check(Policy.prompt("en", u, s.tool, r.target) == e.prompt_en, "%s: prompt en %s" % [at, Policy.prompt("en", u, s.tool, r.target)])
				if e.order != null:
					var ids: Array = []
					for o in r.order:
						ids.append(o.id)
					check(same(ids, e.order), "%s: order %s, browser %s" % [at, ids, e.order])
				else:
					check(r.order == null, "%s: no ordered list in a boat" % at)
				answers += 1
			elif step.op == "press":
				var s: Dictionary = world.snapshot()
				var u: Dictionary = world.ui()
				var e: Dictionary = step.expect
				check(same(lock, e.lock_before), "%s: lock before the press" % at)
				var r: Dictionary
				if step.button == "X":
					r = Policy.press_x(s, lock, u, height)
				else:
					r = Policy.press_interact(s, lock, u, height)
				lock = r.lock
				world.set_cooldown(r.cooldown)
				check(r.action == e.action, "%s: %s action %s, browser %s" % [at, step.button, r.action, e.action])
				check(same(view(r.target), e.target), "%s: press target %s, browser %s" % [at, view(r.target), e.target])
				check(same(lock, e.lock), "%s: lock after the press %s, browser %s" % [at, lock, e.lock])
				check(float(r.cooldown) == float(e.cooldown), "%s: cooldown %s, browser %s" % [at, r.cooldown, e.cooldown])
				check(same(r.tool_ok, e.tool_ok), "%s: tool_ok %s, browser %s" % [at, r.tool_ok, e.tool_ok])
				check(same(r.hit, e.hit), "%s: hit %s, browser %s" % [at, r.hit, e.hit])
				if step.has("then"):
					world.apply_then(step.then)
				answers += 1
			else:
				world.apply(step)
	check(answers >= 220, "replayed %d browser answers" % answers)
	print("  replayed %d browser answers from %d cases" % [answers, g.cases.size()])
	return true


func _view_expect(t) -> Variant:
	if t == null:
		return null
	return {"kind": t.kind, "id": t.id, "x": t.x, "y": t.y}


## The golden file holds every case the brief names, and every kind.
func test_golden_covers_brief() -> bool:
	var g := golden()
	var ids := {}
	var kinds := {}
	var actions := {}
	for c in g.cases:
		ids[c.id] = true
		for step in c.steps:
			if step.has("expect"):
				if step.op == "prompt" and step.expect.target != null:
					kinds[step.expect.target.kind] = true
				if step.op == "press":
					actions[step.expect.action] = true
	for id in ["aim_and_distance", "same_level", "cave_ignores_levels", "scene_filter_outside", "scene_filter_cave",
			"tool_versus_interaction", "nups_or_rock_from_left", "nups_or_rock_from_right", "lock_exact_boundary",
			"empty_resets_lock", "ties", "npc_resource_tie", "drop_not_interaction", "same_backing_new_list", "different_object_same_spot", "moved_object",
			"depleted_and_picked", "fresh_check_at_press", "cooldown", "prompt_modes", "x_paths", "boat_keeps_lock",
			"home_door_lock", "npc_holds_lock", "cave_actions", "range_outside", "range_cave", "whale_range"]:
		check(ids.has(id), "golden case %s" % id)
	for kind in Policy.RANGE:
		check(kinds.has(kind), "golden target of kind %s" % kind)
	check(kinds.has("whale") and kinds.has("boatExit"), "golden boat answers")
	for a in ["collect", "pick_up", "open_craft", "open_fire", "open_furnace", "open_chest", "open_garden", "talk", "whale",
			"go_ashore", "rest", "enter_home", "claim_rainbow", "take_crystal", "greet_nups", "door", "leave_cave",
			"need_pickaxe_torch", "jump", "ignored", "build_place", "rotate_build", "swing", "swing_collect", "hit_wall",
			"hit_creature", "bow_shot", "fish"]:
		check(actions.has(a), "golden press answer %s" % a)
	var src_text := FileAccess.get_file_as_string("res://fixtures/browser_golden.mjs")
	check(src_text.contains("extractFunction") and src_text.contains("'chooseTarget'"), "golden generator copies chooseTarget from src/game.js")
	check(g.source.copied_functions.has("chooseTarget") and g.source["src/game.js"].length() == 64, "golden file names its source and hash")
	return true


func test_ranges_every_kind() -> bool:
	for kind in Policy.RANGE:
		var r: float = Policy.RANGE[kind]
		var extra := {}
		var place := "outside"
		if kind in ["crystal", "exit"]:
			place = "cave"
			extra = {"in_cave": true}
		if kind == "alien":
			extra = {"arrived": true}
		if kind == "rainbow":
			extra = {"until": 200.0}
		if kind == "drop":
			extra = {"item": "wood", "amount": 1}
		if kind == "resource":
			extra = {"type": "berries"}
		var at := Policy.candidates(snap([src(kind, "k", 640.0 + r, 640.0, extra)], {"place": place}), flat0)
		check(at.is_empty(), "%s at exactly %.0f px does not count" % [kind, r])
		var inside := Policy.candidates(snap([src(kind, "k", 640.0 + r - 0.000001, 640.0, extra)], {"place": place}), flat0)
		check(inside.size() == 1, "%s just inside %.0f px counts" % [kind, r])
		var other_level := Policy.candidates(snap([src(kind, "k", 650.0, 640.0, extra)], {"place": place}),
			func(x: float, _y: float) -> int: return 1 if x > 645.0 else 0)
		check(other_level.size() == (1 if place == "cave" else 0), "%s on another level: %s" % [kind, "counts in a cave" if place == "cave" else "does not count outside"])
	var wrong_place := Policy.candidates(snap([src("npc", "n", 650.0, 640.0, {"name": "LEINA"})], {"place": "cave"}), flat0)
	check(wrong_place.is_empty(), "an outside kind never counts in a cave")
	return true


func test_score_terms() -> bool:
	var s := snap([])
	var c := {"kind": "resource", "type": "berries", "x": 660.0, "y": 640.0, "d": 20.0}
	check(Policy.score(c, s, false) == 16.0, "aim straight at it: d - 4")
	c.x = 620.0
	check(Policy.score(c, s, false) == 24.0, "aim away: d + 4")
	c.x = 640.0
	c.y = 660.0
	check(Policy.score(c, s, false) == 20.0, "aim across: d")
	check(Policy.score(c, s, true) == 28.0, "resource with an interaction in range: + 8")
	c.type = "wood"
	check(Policy.score(c, s, false) == 2.0, "axe on a tree, no interaction: - 18")
	check(Policy.score(c, s, true) == 28.0, "axe on a tree with an interaction: no bonus, + 8")
	s.tool = "pickaxe"
	check(Policy.score(c, s, false) == 20.0, "pickaxe on a tree: no bonus")
	c.type = "copperOre"
	check(Policy.score(c, s, false) == 2.0, "pickaxe on copper ore: - 18")
	var zero := {"kind": "resource", "type": "berries", "x": 640.0, "y": 640.0, "d": 0.0}
	check(Policy.score(zero, s, false) == 0.0, "standing on it: no division by zero, score 0")
	var drop := {"kind": "drop", "type": "", "x": 640.0, "y": 660.0, "d": 20.0}
	check(Policy.score(drop, s, true) == 20.0, "drops get neither bonus nor penalty")
	return true


## Godot's sort_custom is not stable. The module adds the insertion index as the
## tie-break, so 60 equal scores keep their order.
func test_stable_ties_many() -> bool:
	var sources: Array = []
	for i in 60:
		sources.append(src("resource", "bush_%02d" % i, 640.0, 660.0, {"type": "berries"}))
	sources.append(src("drop", "drop_last", 640.0, 620.0, {"item": "wood", "amount": 1}))
	var r := Policy.resolve(snap(sources), null, flat0)
	check(r.target.id == "drop_last", "equal score: the drop group comes first although listed last")
	var ids: Array = []
	for o in r.order:
		ids.append(o.id)
	var want: Array = ["drop_last"]
	for i in 60:
		want.append("bush_%02d" % i)
	check(same(ids, want), "60 equal scores keep world order")
	return true


func test_lock_boundary_exact() -> bool:
	var a := src("resource", "a", 640.0, 652.0, {"type": "berries"})
	var r := Policy.resolve(snap([a]), null, flat0)
	var lock = r.lock
	check(lock.id == "a", "alone: a")
	for y in [629.5, 630.0, 630.0009765625]:
		var b := src("resource", "b", 640.0, y, {"type": "berries"})
		var r2 := Policy.resolve(snap([a, b]), lock, flat0)
		var keep: bool = y <= 630.0
		check(r2.target.id == ("a" if keep else "b"), "b at %s px: %s" % [640.0 - y, "a held" if keep else "b wins"])
	return true


func test_lock_identity() -> bool:
	var a := src("drop", "old", 640.0, 660.0, {"item": "wood", "amount": 3})
	var b := src("npc", "leina", 640.0, 621.0, {"name": "LEINA"})
	var lock := {"kind": "drop", "id": "old", "x": 640.0, "y": 660.0}
	check(Policy.resolve(snap([a.duplicate(), b.duplicate()]), lock, flat0).target.id == "old", "new list, same object: held")
	var renamed := a.duplicate()
	renamed.id = "new"
	check(Policy.resolve(snap([renamed, b]), lock, flat0).target.id == "leina", "other object at the same spot: not held")
	var moved := a.duplicate()
	moved.x = 640.25
	check(Policy.resolve(snap([moved, b]), lock, flat0).target.id == "leina", "same object moved a quarter pixel: not held")
	var other_kind := {"kind": "resource", "id": "old", "x": 640.0, "y": 660.0}
	check(not Policy.holds({"kind": "drop", "id": "old", "x": 640.0, "y": 660.0}, other_kind), "same id under another kind: not held")
	var stump := src("resource", "tree", 640.0, 660.0, {"type": "wood", "alive": false})
	var rival := src("resource", "rival", 640.0, 621.0, {"type": "berries"})
	var tlock := {"kind": "resource", "id": "tree", "x": 640.0, "y": 660.0}
	var r := Policy.resolve(snap([stump, rival], {"tool": "hand"}), tlock, flat0)
	check(r.target.id == "tree" and r.target.label_et == "Eemalda känd", "a felled tree is the same target as a stump")
	stump.removed = true
	r = Policy.resolve(snap([stump, rival], {"tool": "hand"}), tlock, flat0)
	check(r.target.id == "rival", "a removed stump is gone")
	return true


## Held at score 20 against a rival at 19: every kind keeps the lock except the
## home door, which 0.6 rebuilds on every call. Resources are left out because an
## interaction in range adds 8 to them (test_score_terms).
func test_home_door_never_held() -> bool:
	for kind in Policy.RANGE:
		if kind in ["crystal", "exit", "resource"]:
			continue
		var held := src(kind, "held", 640.0, 660.0, {"arrived": true, "until": 200.0, "item": "wood", "amount": 1, "name": "N"})
		var rival := src("bench" if kind == "door" else "door", "rival", 640.0, 621.0)
		var lock := {"kind": kind, "id": "held", "x": 640.0, "y": 660.0}
		var r := Policy.resolve(snap([held, rival], {"tool": "hand"}), lock, flat0)
		check(r.order[0].id == "rival" and r.order[1].score == 20.0, "%s: rival best at 19, held at 20" % kind)
		var want := "rival" if kind == "prefab" else "held"
		check(r.target.id == want, "%s within 2 of the best: %s" % [kind, "not held (new object every call in 0.6)" if kind == "prefab" else "held"])
	return true


func test_empty_resets_lock() -> bool:
	var lock := {"kind": "resource", "id": "a", "x": 640.0, "y": 652.0}
	var r := Policy.resolve(snap([]), lock, flat0)
	check(r.target == null and r.lock == null, "nothing in range: no target, lock cleared")
	r = Policy.resolve(snap([src("resource", "a", 640.0, 652.0, {"type": "berries", "alive": false})]), lock, flat0)
	check(r.lock == null, "only a depleted bush: lock cleared")
	return true


func test_boat_and_room_leave_lock() -> bool:
	var lock := {"kind": "npc", "id": "salty", "x": 1.0, "y": 2.0}
	var boat := snap([src("resource", "bush", 640.0, 620.0, {"type": "berries"})], {"in_boat": true, "whale_x": 5000.0, "whale_y": 640.0})
	var r := Policy.resolve(boat, lock, flat0)
	check(r.target.kind == "boatExit" and r.target.x == 640.0 and same(r.lock, lock), "boat: go ashore, lock unchanged")
	boat.whale_x = 879.0
	r = Policy.resolve(boat, lock, flat0)
	check(r.target.kind == "whale" and same(r.lock, lock), "whale 239 px away")
	boat.whale_x = 880.0
	check(Policy.resolve(boat, lock, flat0).target.kind == "boatExit", "whale exactly 240 px away does not count")
	var p := Policy.press_interact(boat, lock, ready_ui(), flat0)
	check(p.action == "go_ashore" and same(p.lock, lock), "E in the boat: go ashore, lock unchanged")
	var room := snap([src("resource", "bush", 640.0, 620.0, {"type": "berries"})], {"place": "room"})
	r = Policy.resolve(room, lock, flat0)
	check(r.room_not_covered and same(r.lock, lock), "room: not covered here, lock unchanged")
	check(Policy.press_interact(room, lock, ready_ui(), flat0).action == "room_not_covered", "E in a room: not covered")
	return true


func test_ignored_presses_leave_lock() -> bool:
	var lock := {"kind": "npc", "id": "salty", "x": 1.0, "y": 2.0}
	var s := snap([src("resource", "bush", 640.0, 620.0, {"type": "berries"})])
	for u in [{"cooldown": 0.01}, {"paused": true}, {"started": false}, {"death": true}]:
		var p := Policy.press_interact(s, lock, ready_ui(u), flat0)
		check(p.action == "ignored" and same(p.lock, lock) and p.target == null, "E ignored with %s" % [u])
	var b := Policy.press_interact(s, lock, ready_ui({"build": true}), flat0)
	check(b.action == "build_place" and same(b.lock, lock), "E in build mode places; no target query")
	var x := Policy.press_x(s, lock, ready_ui({"cooldown": 0.2}), flat0)
	check(x.action == "ignored" and same(x.lock, lock) and x.cooldown == 0.2, "X swing during cooldown: ignored")
	for u in [{"paused": true}, {"started": false}, {"death": true}]:
		check(Policy.press_x(s, lock, ready_ui(u), flat0).action == "ignored", "X ignored with %s" % [u])
	var e := Policy.press_interact(s, lock, ready_ui(), flat0)
	check(e.action == "collect" and e.cooldown == 0.28 and e.lock.id == "bush", "E collects and sets 0.28 s")
	return true


## The prompt never feeds the press. Whatever changed between them, the press decides
## from the world at the press: depleted, moved away, another level, aim turned.
func test_fresh_check_at_press() -> bool:
	var a := src("resource", "a", 640.0, 620.0, {"type": "berries"})
	var b := src("resource", "b", 662.0, 640.0, {"type": "berries"})
	var shown := Policy.resolve(snap([a, b]), null, flat0)
	check(shown.target.id == "b", "prompt shows b")
	var turned := Policy.press_interact(snap([a, b], {"aim_x": 0.0, "aim_y": -1.0}), shown.lock, ready_ui(), flat0)
	check(turned.target.id == "a", "aim turned between prompt and press: the press takes a (0.6 does the same with the mouse)")
	var gone := a.duplicate()
	gone.alive = false
	var p := Policy.press_interact(snap([gone]), shown.lock, ready_ui(), flat0)
	check(p.action == "jump" and p.lock == null, "target depleted before the press: jump, lock cleared")
	var lifted := Policy.press_interact(snap([a, b]), shown.lock, ready_ui(), func(x: float, _y: float) -> int: return 1 if x > 650.0 else 0)
	check(lifted.target.id == "a", "b now on another level at the press: a")
	var calls := [0]
	var counting := func(_x: float, _y: float) -> int:
		calls[0] += 1
		return 0
	Policy.press_interact(snap([a, b]), shown.lock, ready_ui(), counting)
	check(calls[0] == 4, "the press asks the level of both targets and the player again: %d calls" % calls[0])
	return true


## Random worlds: the press answers what the prompt answered for the same world, the
## lock is the answer, and the chosen target is the best or a held one within 2.
func test_shared_answer_random() -> bool:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4004
	var kinds := ["drop", "resource", "npc", "chest", "bench", "fire", "alien", "door"]
	var types := ["berries", "wood", "stone", "ironOre", "herbs", "branch"]
	for n in 3000:
		var sources: Array = []
		for i in rng.randi_range(0, 7):
			var k: String = kinds[rng.randi_range(0, kinds.size() - 1)]
			sources.append(src(k, "%s_%d" % [k, i], 640.0 + rng.randf_range(-60, 60), 640.0 + rng.randf_range(-60, 60),
				{"type": types[rng.randi_range(0, types.size() - 1)], "item": "wood", "amount": 1, "name": "N", "arrived": true,
				"alive": rng.randf() > 0.15}))
		var ang := rng.randf() * TAU
		var s := snap(sources, {"aim_x": cos(ang), "aim_y": sin(ang), "tool": ["axe", "pickaxe", "hand"][rng.randi_range(0, 2)]})
		var lock = null
		if not sources.is_empty() and rng.randf() > 0.3:
			var l: Dictionary = sources[rng.randi_range(0, sources.size() - 1)]
			lock = {"kind": l.kind, "id": l.id, "x": l.x, "y": l.y}
		var r := Policy.resolve(s, lock, flat0)
		var again := Policy.resolve(s, r.lock, flat0)
		check(same(view(again.target), view(r.target)), "round %d: asking twice gives the same answer" % n)
		var p := Policy.press_interact(s, lock, ready_ui(), flat0)
		check(same(view(p.target), view(r.target)) and same(p.lock, r.lock), "round %d: E answers what the prompt answered" % n)
		check(same(r.lock, Policy.lock_of(r.target)), "round %d: the lock is the answer" % n)
		if r.target != null:
			var best: Dictionary = r.order[0]
			var ok: bool = r.target.id == best.id or (lock != null and r.target.id == lock.id and r.target.score <= best.score + 2.0)
			check(ok, "round %d: best, or held within 2" % n)
			if r.target.kind != "resource":
				var x := Policy.press_x(s, lock, ready_ui(), flat0)
				check(x.action == "swing", "round %d: X with a non-resource answer only swings" % n)
		else:
			check(r.lock == null, "round %d: no target, no lock" % n)
	return true


func test_x_order() -> bool:
	var tree := src("resource", "tree", 640.0, 676.0, {"type": "wood"})
	var s := snap([tree], {"walls": [{"id": "w", "x": 692.0, "y": 640.0}]})
	check(Policy.press_x(s, null, ready_ui(), flat0).action == "hit_wall", "axe, wall at 52 px: wall")
	s.walls = [{"id": "w", "x": 693.0, "y": 640.0}]
	check(Policy.press_x(s, null, ready_ui(), flat0).action == "swing_collect", "wall at exactly 53 px: the tree")
	s.walls = [{"id": "w", "x": 680.0, "y": 640.0}]
	s.tool = "pickaxe"
	var p := Policy.press_x(s, null, ready_ui(), flat0)
	check(p.action == "swing_collect" and p.tool_ok == false, "pickaxe ignores walls and swings at the tree, wrong tool")
	s.creatures = [{"id": "fox", "x": 640.0, "y": 588.0}, {"id": "hare", "x": 640.0, "y": 600.0}]
	p = Policy.press_x(s, null, ready_ui(), flat0)
	check(p.action == "hit_creature" and p.hit == "hare", "nearest creature under 52 px: hare (fox at 52 px does not count)")
	s.place = "cave"
	s.cave_kind = "forest"
	tree.in_cave = true
	s.creatures = [{"id": "bat", "x": 640.0, "y": 620.0, "in_cave": true, "cave_kind": "volcano", "hp": 2}, {"id": "dead", "x": 640.0, "y": 630.0, "in_cave": true, "cave_kind": "forest", "hp": 0}]
	check(Policy.press_x(s, null, ready_ui(), flat0).action == "swing_collect", "cave: bats of the other cave and dead bats do not count")
	s.place = "outside"
	tree.in_cave = false
	s.creatures = []
	s.tool = "bow"
	check(Policy.press_x(s, null, ready_ui({"cooldown": 0.3}), flat0).action == "bow_shot", "bow: X shoots at once, cooldown or not")
	s.tool = "rod"
	check(Policy.press_x(s, null, ready_ui(), flat0).action == "fish", "rod: X casts")
	check(Policy.press_x(s, null, ready_ui({"build": true}), flat0).action == "rotate_build", "build mode: X rotates")
	return true


func test_prompt_order() -> bool:
	var t := {"label_et": "Korja marju", "label_en": "Gather berries"}
	check(Policy.prompt("et", ready_ui({"build": true, "fishing": true, "cliff_hint": true}), "rod", t) == Policy.PROMPT.et.build_mouse, "build first")
	check(Policy.prompt("en", ready_ui({"build": true, "pad": true}), "axe", null) == Policy.PROMPT.en.build_pad, "build on the pad")
	check(Policy.prompt("et", ready_ui({"fishing": true, "charge_power": 0.5}), "axe", t) == Policy.PROMPT.et.fishing, "fishing before bow and target")
	check(Policy.prompt("et", ready_ui({"charge_power": 0.125}), "axe", t) == "Vibu laeb · 13% · vabasta RT / tühik", "bow charge rounds half up")
	check(Policy.prompt("et", ready_ui({"charge_power": 0.0}), "axe", t) == "Vibu laeb · 0% · vabasta RT / tühik", "bow charge at 0")
	check(Policy.prompt("en", ready_ui(), "rod", t) == "A / E · Gather berries", "target before the rod")
	check(Policy.prompt("en", ready_ui({"rod_shore": true}), "rod", null) == "RT / Space · Catch fish", "rod at the shore")
	check(Policy.prompt("en", ready_ui({"rod_shore": true}), "axe", null) == "A / E · Jump", "shore without the rod: jump")
	check(Policy.prompt("et", ready_ui({"cliff_hint": true, "fishing": true}), "rod", null) == Policy.PROMPT.et.ledge, "ledge hint replaces fishing when there is no target")
	check(Policy.prompt("et", ready_ui({"cliff_hint": true}), "axe", t) == "A / E · Korja marju", "a target hides the ledge hint")
	return true


func test_strings_et_en() -> bool:
	for lang in ["et", "en"]:
		for key in Policy.PROMPT.et:
			check(Policy.PROMPT[lang].has(key), "%s prompt %s" % [lang, key])
	for table in [Policy.KIND_LABEL, Policy.RESOURCE_LABEL, Policy.NAMES]:
		for key in table:
			check(table[key].size() == 2 and table[key][0] != "" and table[key][1] != "", "two languages for %s" % key)
	var text := FileAccess.get_file_as_string("res://target_policy.gd") + FileAccess.get_file_as_string("res://fixtures/browser_golden.mjs")
	check(not text.contains(String.chr(0x2014)) and not text.contains(String.chr(0x2013)), "no long dashes")
	return true


# ---------- demo scene (synthetic keyboard and pad events) ----------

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


func new_scene(map_id := "camp") -> Node:
	var s = DemoScene.instantiate()
	s.auto_frames = false
	root.add_child(s)
	s.load_map(map_id)
	return s


func drop_scene(s: Node) -> void:
	root.remove_child(s)
	s.free()


func frames(s, n: int, dt := 1.0 / 60.0) -> void:
	for i in n:
		s.step(dt)


## Tap a key or button: press, then release.
func tap(s, ev: InputEvent) -> void:
	s.handle_event(ev)
	var up = ev.duplicate()
	up.pressed = false
	s.handle_event(up)


func target_id(s) -> String:
	var t = s.ctl.view.get("target")
	return "" if t == null else String(t.id)


## The world without the pad flag, which only says which device was used last.
func world_view(w: Dictionary) -> Dictionary:
	var c := w.duplicate(true)
	c.ui.erase("pad")
	return c


func press_view(r: Dictionary) -> Dictionary:
	return {"action": r.action, "target": view(r.target), "lock": r.lock, "cooldown": r.cooldown, "tool_ok": r.tool_ok, "hit": r.hit}


## Each map's first frame gives the module's own answer, and the answer the map text claims.
func test_scene_maps_match_module() -> bool:
	var expect := {"camp": "npc_leina", "nups_rock": "nups", "lock": "bush_south", "ledge": "tree_ledge", "cave": "crystal", "x_order": "tree_x"}
	for id in Maps.ORDER:
		var s = new_scene(id)
		frames(s, 1)
		var cw = CaseWorld.new(Maps.world(id))
		var r := Policy.resolve(cw.snapshot(), null, Callable(cw, "height_at"))
		check(same(view(s.ctl.view.target), view(r.target)), "%s: scene target is the module's" % id)
		check(same(s.ctl.lock, r.lock), "%s: scene lock is the module's" % id)
		check(s.ctl.prompt_line == Policy.prompt("et", cw.ui(), cw.w.tool, r.target), "%s: prompt is the module's" % id)
		check(target_id(s) == expect[id], "%s: target %s" % [id, expect[id]])
		check(Maps.TITLE.et.has(id) and Maps.TITLE.en.has(id) and Maps.TRY.et.has(id) and Maps.TRY.en.has(id), "%s: title and hint in et and en" % id)
		drop_scene(s)
	# Camp: LEINA wins only because the bush gets +8 while an interaction is in range.
	var s = new_scene("camp")
	frames(s, 1)
	var bush := {}
	var leina := {}
	var drop := {}
	for c in s.ctl.view.order:
		if c.id == "bush_camp":
			bush = c
		elif c.id == "npc_leina":
			leina = c
		elif c.id == "drop_wood":
			drop = c
	check(is_equal_approx(bush.score, 30.0) and is_equal_approx(leina.score, 24.0), "camp: bush 30, LEINA 24")
	check(Policy.score(bush, s.ctl.snapshot(), false) < leina.score, "camp: without the +8 the bush would win")
	check(is_equal_approx(drop.score, drop.d - 4.0 * ((drop.y - 650.0) / drop.d)), "camp: the drop gets no +8")
	drop_scene(s)
	# Nups and the rock: facing the rock with the pickaxe, Nups still wins by 2 points.
	s = new_scene("nups_rock")
	frames(s, 1)
	check(s.ctl.view.order.size() == 2 and s.ctl.view.order[0].id == "nups" and is_equal_approx(s.ctl.view.order[0].score, 18.0)
		and is_equal_approx(s.ctl.view.order[1].score, 20.0), "nups_rock: Nups 18, rock 20 (no pickaxe bonus while Nups is in range)")
	drop_scene(s)
	# Ledge: the bush is closer but on level 1.
	s = new_scene("ledge")
	frames(s, 1)
	var ids: Array = []
	for c in s.ctl.view.order:
		ids.append(c.id)
	check(ids == ["tree_ledge"], "ledge: only the tree counts")
	check(Vector2(660, 640).distance_to(Vector2(670, 610)) < Policy.RANGE.resource, "ledge: the bush is inside its range")
	check(s._lines.other.text == "Ulatuses, aga teisel tasemel (ei loe): Korja marju", "ledge: the panel names the bush on level 1")
	drop_scene(s)
	return true


## E and pad A give the same answer and leave the same world, on every map.
func test_scene_e_equals_pad_a() -> bool:
	for id in Maps.ORDER:
		var a = new_scene(id)
		var b = new_scene(id)
		frames(a, 1)
		frames(b, 1)
		var direct := Policy.press_interact(a.ctl.snapshot(), a.ctl.lock, a.ctl.ui(), Callable(a.ctl, "height_at"))
		tap(a, key(KEY_E))
		tap(b, pad(JOY_BUTTON_A))
		check(a.ctl.presses.size() == 1 and b.ctl.presses.size() == 1, "%s: one press each" % id)
		check(a.ctl.last_press.source == "e" and b.ctl.last_press.source == "a", "%s: sources recorded" % id)
		check(same(press_view(a.ctl.last_press.result), press_view(b.ctl.last_press.result)), "%s: E and A give the same answer" % id)
		check(same(press_view(a.ctl.last_press.result), press_view(direct)), "%s: the answer is the module's" % id)
		frames(a, 1)
		frames(b, 1)
		check(same(world_view(a.ctl.world.w), world_view(b.ctl.world.w)), "%s: same world after E and after A" % id)
		check(same(a.ctl.lock, b.ctl.lock) and a.ctl.prompt_line == b.ctl.prompt_line, "%s: same lock and prompt after" % id)
		drop_scene(a)
		drop_scene(b)
	return true


## Codex's case: the prompt points at Nups, pad X swings and does not mine.
func test_scene_x_while_prompt_shows_nups() -> bool:
	var s = new_scene("nups_rock")
	frames(s, 1)
	check(s.ctl.prompt_line == "A / E · Ütle Nupsile tere", "prompt shows Nups")
	check(s.ctl.tool() == "pickaxe" and s.ctl.aim() == Vector2(1, 0), "pickaxe in hand, facing the rock")
	tap(s, pad(JOY_BUTTON_X))
	var r: Dictionary = s.ctl.last_press.result
	check(r.action == "swing" and r.target.kind == "alien", "pad X swings at the target Nups")
	check(r.tool_ok == null and is_equal_approx(r.cooldown, Policy.ATTACK_COOLDOWN), "no tool check, 0.35 s cooldown")
	check(bool(s.ctl.world.w.sources[0].alive), "the rock is not mined")
	check(s.ctl.last_press.effect == "", "no effect on the map")
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "ignored", "E right after the swing waits for the cooldown")
	frames(s, 22)
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "greet_nups", "then E greets Nups")
	frames(s, 1)
	check(s.ctl.prompt_line == "A / E · Kaevanda kivi", "Nups is a friend, the prompt moves to the rock")
	tap(s, pad(JOY_BUTTON_X))
	r = s.ctl.last_press.result
	check(r.action == "swing_collect" and r.target.id == "rock_meteor" and r.tool_ok == true, "now pad X mines the rock")
	check(not bool(s.ctl.world.w.sources[0].alive), "the rock is used up (demo effect)")
	drop_scene(s)
	return true


## One press per key or button going down. Echo and holding do not repeat. E and
## pad A are tracked apart, as browser keydown and readPad are.
func test_scene_press_edges() -> bool:
	var s = new_scene("camp")
	frames(s, 1)
	s.handle_event(key(KEY_E))
	check(s.ctl.presses.size() == 1 and s.ctl.last_press.result.action == "talk", "E talks to LEINA")
	for i in 60:
		if i % 4 == 0:
			s.handle_event(key(KEY_E, true, true))
		if i % 20 == 0:
			s.handle_event(key(KEY_E))
		s.step(1.0 / 60.0)
	check(s.ctl.presses.size() == 1, "held E with echo does not press again")
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.presses.size() == 2 and s.ctl.last_press.source == "a", "pad A while E is held is its own press")
	s.handle_event(pad(JOY_BUTTON_A))
	check(s.ctl.presses.size() == 2, "held pad A does not press again")
	s.handle_event(key(KEY_E, false))
	s.handle_event(pad(JOY_BUTTON_A, false))
	check(s.ctl.presses.size() == 2, "releases do not press")
	s.handle_event(key(KEY_E))
	check(s.ctl.presses.size() == 3, "E again after the release")
	s.handle_event(key(KEY_SPACE))
	s.handle_event(key(KEY_SPACE, true, true))
	check(s.ctl.presses.size() == 4 and s.ctl.last_press.button == "x", "Space once")
	drop_scene(s)
	return true


## The press asks again at the press. The aim turns between frames, the prompt still
## shows the old target, and E acts on the target of the world at the press.
func test_scene_fresh_check_at_press() -> bool:
	var s = new_scene("lock")
	frames(s, 1)
	check(target_id(s) == "bush_south" and s.ctl.prompt_line == "A / E · Korja marju", "prompt shows the south bush")
	for i in 11:
		tap(s, key(KEY_J))
	check(target_id(s) == "bush_south", "no frame yet: the shown target is still the south bush")
	tap(s, key(KEY_E))
	var r: Dictionary = s.ctl.last_press.result
	check(r.action == "collect" and r.target.id == "bush_north", "E collects the north bush, from the aim at the press")
	check(r.lock.id == "bush_north", "the press moved the lock")
	check(s.ctl.lock != null and s.ctl.lock.id == "bush_north", "the controller keeps the lock from the press")
	drop_scene(s)
	return true


## The lock band: turning the aim 10 degrees per J press from straight down.
## sin(angle) is the aim's y. Fresh, the south bush wins while y > 0. Held, it stays
## until its score is more than 2 worse: y below -0.25 (20 degrees past level).
func test_scene_lock_band() -> bool:
	var s = new_scene("lock")
	frames(s, 1)
	var seen: Array = []
	for i in 12:
		if i > 0:
			tap(s, key(KEY_J))
		frames(s, 1)
		seen.append(target_id(s))
		if i == 10:
			check(s.ctl.best_without_lock().id == "bush_north", "at -10 degrees a fresh choice is the north bush")
			check(target_id(s) == "bush_south", "at -10 degrees the lock still holds the south bush")
	check(seen.slice(0, 11).count("bush_south") == 11, "south held from 90 down to -10 degrees")
	check(seen[11] == "bush_north", "at -20 degrees the north bush takes over")
	for i in 3:
		tap(s, key(KEY_K))
		frames(s, 1)
	check(target_id(s) == "bush_north", "turning back to +10 degrees, the north bush is held")
	check(s.ctl.best_without_lock().id == "bush_south", "while a fresh choice would be the south bush")
	tap(s, key(KEY_K))
	frames(s, 1)
	check(target_id(s) == "bush_south", "at +20 degrees the south bush takes over again")
	drop_scene(s)
	return true


## X ignores the prompt for walls and creatures: wall, then fox, only then the tree.
func test_scene_x_order() -> bool:
	var s = new_scene("x_order")
	frames(s, 1)
	check(s.ctl.prompt_line == "A / E · Raiu puud", "prompt shows the tree")
	var direct := Policy.press_x(s.ctl.snapshot(), s.ctl.lock, s.ctl.ui(), Callable(s.ctl, "height_at"))
	tap(s, pad(JOY_BUTTON_X))
	check(s.ctl.last_press.result.action == "hit_wall" and s.ctl.last_press.result.hit == "wall_x", "X hits the wall first")
	check(same(press_view(s.ctl.last_press.result), press_view(direct)), "the answer is the module's")
	frames(s, 25)
	s.handle_event(key(KEY_S))
	frames(s, 4)
	s.handle_event(key(KEY_S, false))
	tap(s, pad(JOY_BUTTON_X))
	check(s.ctl.last_press.result.action == "hit_creature" and s.ctl.last_press.result.hit == "fox", "a few px down: X hits the fox")
	check(target_id(s) == "tree_x", "while the prompt still shows the tree")
	frames(s, 25)
	s.handle_event(key(KEY_D))
	frames(s, 6)
	s.handle_event(key(KEY_D, false))
	tap(s, pad(JOY_BUTTON_X))
	var r: Dictionary = s.ctl.last_press.result
	check(r.action == "swing_collect" and r.target.id == "tree_x" and r.tool_ok == true, "out of the fox's reach: X chops the tree")
	drop_scene(s)
	return true


## The cooldown runs in the frame after the press. A felled tree leaves a stump.
func test_scene_cooldown_and_stump() -> bool:
	var s = new_scene("x_order")
	frames(s, 1)
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "collect" and s.ctl.last_press.result.tool_ok == true, "E chops the tree at once")
	check(s.ctl.last_press.effect == "stump", "the tree is down, the stump stays (demo effect)")
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "ignored", "second E in the same frame is ignored")
	frames(s, 16)
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "ignored", "16 frames later the 0.28 s cooldown is still running")
	frames(s, 1)
	check(s.ctl.prompt_line == "A / E · Eemalda känd", "prompt shows the stump")
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "collect" and s.ctl.last_press.effect == "removed", "17 frames later E removes the stump")
	frames(s, 1)
	check(target_id(s) == "", "nothing left in range")
	check(s.ctl.prompt_line == "A / E · Hüppa", "prompt falls back to jump")
	drop_scene(s)
	return true


## The HUD modes change the prompt text, not what A / E acts on.
func test_scene_prompt_modes() -> bool:
	var s = new_scene("camp")
	frames(s, 1)
	tap(s, key(KEY_M))
	frames(s, 1)
	check(s.ctl.mode == "build" and s.ctl.prompt_line == Policy.PROMPT.et.build_mouse, "build mode on the keyboard")
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "build_place", "E builds")
	tap(s, key(KEY_SPACE))
	check(s.ctl.last_press.result.action == "rotate_build", "Space rotates")
	tap(s, pad(JOY_BUTTON_Y))
	frames(s, 1)
	check(s.ctl.mode == "fishing" and s.ctl.prompt_line == Policy.PROMPT.et.fishing, "fishing text")
	tap(s, pad(JOY_BUTTON_A))
	check(s.ctl.last_press.result.action == "talk", "A still talks to LEINA while the prompt shows fishing")
	tap(s, key(KEY_M))
	frames(s, 1)
	check(s.ctl.prompt_line == "Vibu laeb · 50% · vabasta RT / tühik", "bow charge text")
	tap(s, key(KEY_E))
	check(s.ctl.last_press.result.action == "talk", "E still talks to LEINA while the prompt shows the bow charge")
	tap(s, key(KEY_M))
	frames(s, 1)
	check(s.ctl.mode == "ledge_hint" and s.ctl.prompt_line == "A / E · Räägi: LEINA", "a target hides the ledge hint")
	tap(s, pad(JOY_BUTTON_Y))
	tap(s, pad(JOY_BUTTON_Y))
	frames(s, 1)
	check(s.ctl.mode == "build" and s.ctl.prompt_line == Policy.PROMPT.et.build_pad, "build mode on the pad")
	drop_scene(s)
	s = new_scene("ledge")
	for i in 4:
		tap(s, key(KEY_M))
	s.handle_event(key(KEY_D))
	frames(s, 40)
	s.handle_event(key(KEY_D, false))
	frames(s, 1)
	check(target_id(s) == "" and s.ctl.prompt_line == Policy.PROMPT.et.ledge, "with no target the ledge hint shows")
	drop_scene(s)
	return true


## Pad X shoots the bow at once (src/game.js:566). Space holds a charge until
## released (:532-534); the hold is out of scope and only recorded.
func test_scene_bow_space_and_pad_x() -> bool:
	var s = new_scene("camp")
	frames(s, 1)
	for i in 3:
		tap(s, key(KEY_T))
	check(s.ctl.tool() == "bow", "T three times: hand, axe, pickaxe, bow")
	tap(s, key(KEY_SPACE))
	check(s.ctl.last_press.result.action == "space_bow_hold_not_covered" and s.ctl.last_press.result.cooldown == 0.0, "Space with the bow is recorded only")
	tap(s, pad(JOY_BUTTON_X))
	check(s.ctl.last_press.result.action == "bow_shot" and is_equal_approx(s.ctl.last_press.result.cooldown, Policy.BOW_COOLDOWN), "pad X shoots at once, 0.25 s")
	tap(s, pad(JOY_BUTTON_X))
	check(s.ctl.last_press.result.action == "bow_shot", "the bow ignores the cooldown")
	tap(s, pad(JOY_BUTTON_RIGHT_SHOULDER))
	tap(s, pad(JOY_BUTTON_RIGHT_SHOULDER))
	check(s.ctl.tool() == "rod", "RB twice: torch, rod")
	tap(s, key(KEY_SPACE))
	check(s.ctl.last_press.result.action == "fish", "Space with the rod casts")
	drop_scene(s)
	return true


## Keyboard and pad reach the same controls.
func test_scene_controls() -> bool:
	var s = new_scene("camp")
	frames(s, 1)
	var start: Vector2 = s.ctl.player()
	s.handle_event(key(KEY_W))
	frames(s, 30)
	s.handle_event(key(KEY_W, false))
	check(is_equal_approx(s.ctl.player().y, start.y - 52.5) and s.ctl.aim() == Vector2(0, -1), "W moves up 105 px/s and aims up")
	tap(s, key(KEY_BACKSPACE))
	check(s.ctl.player() == start, "Backspace restarts the map")
	s.handle_event(axis(JOY_AXIS_LEFT_X, 1.0))
	frames(s, 30)
	s.handle_event(axis(JOY_AXIS_LEFT_X, 0.0))
	check(is_equal_approx(s.ctl.player().x, start.x + 52.5), "left stick moves")
	check(s.ctl.pad, "the pad flag follows the pad")
	s.handle_event(axis(JOY_AXIS_RIGHT_X, -0.6))
	s.handle_event(axis(JOY_AXIS_RIGHT_Y, 0.0))
	frames(s, 1)
	check(s.ctl.aim() == Vector2(-1, 0), "right stick aims")
	s.handle_event(axis(JOY_AXIS_RIGHT_X, 0.15))
	frames(s, 1)
	check(s.ctl.aim() == Vector2(-1, 0), "right stick below 0.2 keeps the aim")
	tap(s, pad(JOY_BUTTON_DPAD_DOWN))
	check(s.ctl.player() == start, "D-pad down restarts the map")
	tap(s, key(KEY_G))
	check(s.ctl.tool() == "rod", "G goes back from hand to rod")
	tap(s, pad(JOY_BUTTON_LEFT_SHOULDER))
	check(s.ctl.tool() == "torch", "LB goes back")
	tap(s, key(KEY_L))
	frames(s, 1)
	check(s.ctl.lang == "en" and s.ctl.prompt_line == "A / E · Talk to: LEINA", "L: English prompt")
	tap(s, pad(JOY_BUTTON_BACK))
	frames(s, 1)
	check(s.ctl.lang == "et" and s.ctl.prompt_line == "A / E · Räägi: LEINA", "Back: Estonian prompt")
	tap(s, key(KEY_PAGEDOWN))
	check(s.ctl.map_id == "nups_rock", "PgDn: next map")
	tap(s, pad(JOY_BUTTON_DPAD_LEFT))
	check(s.ctl.map_id == "camp", "D-pad left: previous map")
	tap(s, key(KEY_6))
	check(s.ctl.map_id == "x_order", "6: sixth map")
	tap(s, key(KEY_TAB))
	check(s.ctl.map_id == "camp", "Tab wraps to the first map")
	tap(s, pad(JOY_BUTTON_DPAD_RIGHT))
	check(s.ctl.map_id == "nups_rock", "D-pad right: next map")
	tap(s, key(KEY_PAGEUP))
	check(s.ctl.map_id == "camp", "PgUp: previous map")
	s.ctl.lang = "en"
	for id in Maps.ORDER:
		s.load_map(id)
		frames(s, 1)
		check(s._prompt.text == s.ctl.prompt_line and s._subtitle.text.contains(Maps.TITLE.en[id]), "%s: labels drawn in English" % id)
	drop_scene(s)
	s = new_scene("ledge")
	s.handle_event(key(KEY_W))
	frames(s, 30)
	s.handle_event(key(KEY_W, false))
	check(s.ctl.player().y >= 620.0, "demo movement stops at the level change")
	drop_scene(s)
	return true


## Every answer the module and the demo can give has text in both languages.
func test_demo_text_complete() -> bool:
	var actions: Array = Policy.ACTION.values()
	actions.append_array(["ignored", "build_place", "room_not_covered", "jump", "need_pickaxe_torch", "rotate_build",
		"bow_shot", "fish", "hit_wall", "hit_creature", "swing_collect", "swing", "space_bow_hold_not_covered"])
	var effects := ["wrong_tool", "stump", "used_up", "removed", "picked", "nups_friend", "crystal_taken"]
	for lang in ["et", "en"]:
		var t: Dictionary = DemoText.TEXT[lang]
		for a in actions:
			check(t.actions.has(a), "%s text for action %s" % [lang, a])
		for e in effects:
			check(t.effects.has(e), "%s text for effect %s" % [lang, e])
		for k in DemoText.TEXT.et:
			check(t.has(k), "%s has %s" % [lang, k])
		for tool in ["hand", "axe", "pickaxe", "bow", "torch", "rod"]:
			check(t.tools.has(tool), "%s tool name %s" % [lang, tool])
	var text := ""
	for path in ["res://demo/target_demo.gd", "res://demo/target_controller.gd", "res://demo/demo_input.gd", "res://fixtures/maps.gd",
			"res://fixtures/case_world.gd", "res://tests/run_tests.gd"]:
		text += FileAccess.get_file_as_string(path)
	check(not text.contains(String.chr(0x2014)) and not text.contains(String.chr(0x2013)), "no long dashes in the demo, fixtures and tests")
	check(not FileAccess.get_file_as_string("res://project.godot").contains("[input]"), "the demo controls stay out of project.godot")
	check(not FileAccess.get_file_as_string("res://target_policy.gd").contains("demo"), "the module does not know the demo")
	return true
