extends SceneTree
## GAME-001 headless tests. From gameplay/GAME-001 run:
##   godot --headless --path . --script res://tests/run_tests.gd
## Exit code 0 when every check passes, 1 otherwise.

const Readiness := preload("res://readiness.gd")
const MockState := preload("res://fixtures/mock_state.gd")
const Scenarios := preload("res://fixtures/scenarios.gd")
const MenuModel := preload("res://demo/menu_model.gd")
const SpyState := preload("res://tests/spy_state.gd")
const MenuScene := preload("res://demo/crafting_menu.tscn")

const TESTS := [
	"test_contract_order",
	"test_module_is_read_only",
	"test_c1_to_c6",
	"test_wrong_station",
	"test_missing_ingredients",
	"test_fuel",
	"test_capacity_changes_with_menu_open",
	"test_full_stack",
	"test_crafted_limit",
	"test_one_shared_result",
	"test_scope_craft_cook_smelt_only",
	"test_scene_confirm_once_per_press",
	"test_scene_controller_focus",
	"test_scene_mouse_inspects_only",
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
	print("GAME-001: %d tests, %d checks, %d failed" % [TESTS.size(), _checks, _failures])
	quit(1 if _failures > 0 else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if not ok:
		_failures += 1
		printerr("  FAIL %s: %s" % [_current, what])


func same(a, b) -> bool:
	return JSON.stringify(a, "", true) == JSON.stringify(b, "", true)


func fresh(name: String) -> Array:
	var s = MockState.new()
	var ctx: Dictionary = Scenarios.apply(s, name)
	return [s, ctx]


# ------------------------------------------------------------ module contract

func test_contract_order() -> bool:
	var spy = SpyState.new()
	spy.reason_text = "Vajad meisterdamislauda."
	spy.craft_ok = true
	check(Readiness.reason(spy, "pickaxe", {}) == "Vajad meisterdamislauda.", "nonempty recipe_reason is returned unchanged")
	check(same(spy.calls, [["recipe_reason", "pickaxe"]]), "can_craft is not asked when a prerequisite fails")

	spy.calls.clear()
	spy.reason_text = ""
	spy.craft_ok = true
	check(Readiness.reason(spy, "fiber", {}) == "", "empty reason and can_craft true gives empty")
	check(same(spy.calls, [["recipe_reason", "fiber"], ["can_craft", "fiber"]]), "recipe_reason first, then can_craft once")

	spy.calls.clear()
	spy.craft_ok = false
	check(Readiness.reason(spy, "fiber", {}) == Readiness.FULL_BAG, "empty reason and can_craft false gives the fallback")
	check(Readiness.FULL_BAG == "Seljakott on täis. Tee ruumi või kasuta hoiukasti.", "fallback is the PC text")

	spy.reason_text = "Lisa jaama kütust."
	check(Readiness.reason(spy, "iron", {}) == "Lisa jaama kütust.", "prerequisite message wins over the fallback")
	return true


func test_module_is_read_only() -> bool:
	var src := FileAccess.get_file_as_string("res://readiness.gd")
	check(src.contains("static func reason(state, id: String, context: Dictionary) -> String:"), "contract signature present")
	for word in ["class_name", "preload", "load(", "FileAccess", "DirAccess", "ResourceLoader", "ProjectSettings", "OS.", "Engine.", ".craft(", "extends Node"]:
		check(not src.contains(word), "module source has no '%s'" % word)
	for name in Scenarios.ORDER:
		var pair := fresh(name)
		var s = pair[0]
		var ctx: Dictionary = pair[1]
		var before: Dictionary = s.snapshot()
		var ctx_before := ctx.duplicate(true)
		for id in s.recipe_ids():
			Readiness.reason(s, id, ctx)
		check(same(s.snapshot(), before), "%s: reason() leaves state unchanged" % name)
		check(same(ctx, ctx_before), "%s: reason() leaves context unchanged" % name)
	return true


# ------------------------------------------------------------ fixture rules

func test_c1_to_c6() -> bool:
	for name in ["C1", "C2", "C3", "C4", "C5", "C6"]:
		var pair := fresh(name)
		var s = pair[0]
		var ctx: Dictionary = pair[1]
		var fits: bool = Scenarios.EXPECTED_FIT[name]
		var r := Readiness.reason(s, "fiber", ctx)
		check(r == ("" if fits else Readiness.FULL_BAG), "%s reason was '%s'" % [name, r])
		var before: Dictionary = s.snapshot()
		var ok: bool = s.craft("fiber", ctx)
		check(ok == fits, "%s craft result" % name)
		if ok:
			check(int(s.bag.get("fiber", 0)) == int(before.bag.get("fiber", 0)) + 3, "%s adds three fibre" % name)
			check(MockState.used_slots(s.bag) <= 20, "%s stays within 20 slots" % name)
		else:
			check(same(s.snapshot(), before), "%s failed craft changes nothing" % name)
	var c4 := fresh("C4")
	c4[0].craft("fiber", c4[1])
	check(int(c4[0].bag.get("herbs", 0)) == 0 and int(c4[0].chest.get("herbs", 0)) == 1, "C4 pays from the bag first")
	var c5 := fresh("C5")
	c5[0].craft("fiber", c5[1])
	check(int(c5[0].chest.get("herbs", 0)) == 0 and int(c5[0].bag.fiber) == 20, "C5 pays from the chest and fills the stack to 20")
	return true


func test_wrong_station() -> bool:
	var pair := fresh("Algus")
	var s = pair[0]
	s.bag["fiber"] = 2
	var ctx := {"near": ["fire"], "chest": true}
	check(Readiness.reason(s, "pickaxe", ctx) == "Vajad meisterdamislauda.", "bench recipe at the fire")
	check(Readiness.reason(s, "iron", ctx) == "Mine jaama kõrvale, et seda kasutada.", "furnace recipe at the fire")
	check(Readiness.reason(s, "pickaxe", {"near": ["bench"], "chest": true}) == "", "same recipe at the bench is ready")
	var m = MenuModel.new(s, ctx)
	m.set_focus(1)
	var before: Dictionary = s.snapshot()
	var result: Dictionary = m.confirm()
	check(result.id == "pickaxe" and not result.crafted, "confirm at the wrong station does not craft")
	check(m.message == "Vajad meisterdamislauda.", "confirm explains the station")
	check(same(s.snapshot(), before), "confirm at the wrong station pays nothing")
	return true


func test_missing_ingredients() -> bool:
	var pair := fresh("Algus")
	var s = pair[0]
	var ctx: Dictionary = pair[1]
	check(Readiness.reason(s, "pickaxe", ctx) == "Puudu: 1 Taimekiud", "pickaxe names the missing fibre")
	s.bag["wood"] = 0
	s.chest["wood"] = 1
	check(Readiness.reason(s, "pickaxe", ctx) == "Puudu: 2 Puit, 1 Taimekiud", "missing counts include the chest")
	var m = MenuModel.new(s, ctx)
	check(m.move(1), "focus moves onto the blocked pickaxe row")
	var d: Dictionary = m.details()
	check(d.id == "pickaxe" and not d.ready, "blocked recipe stays inspectable")
	var wood: Dictionary = d.lines[0]
	check(wood.need == 3 and wood.bag == 0 and wood.chest == 1 and wood.total == 1, "details show bag, chest and total")
	var before: Dictionary = s.snapshot()
	var result: Dictionary = m.confirm()
	check(not result.crafted and m.message == "Puudu: 2 Puit, 1 Taimekiud", "confirm explains without payment")
	check(same(s.snapshot(), before), "nothing paid")
	check(m.index() == 1, "focus stays on the same recipe")
	return true


func test_fuel() -> bool:
	var s = MockState.new()
	s.bag = {"wood": 5}
	s.chest = {"ironOre": 4}
	var ctx := {"near": ["furnace"], "chest": true}
	check(Readiness.reason(s, "iron", ctx) == "Lisa jaama kütust.", "no fuel blocks smelting")
	s.chest = {}
	check(Readiness.reason(s, "iron", ctx) == "Lisa jaama kütust.", "fuel is checked before ingredients, as in browser 0.6")
	s.chest = {"ironOre": 4}
	s.fuel = {"fire": 0.0, "furnace": 7.0}
	check(Readiness.reason(s, "iron", ctx) == "", "fuel makes it ready")
	check(s.craft("iron", ctx), "smelts")
	check(int(s.chest.get("ironOre", 0)) == 2 and int(s.bag.get("iron", 0)) == 1, "ore from chest, bar to bag")
	check(is_equal_approx(float(s.fuel.furnace), 2.0), "one smelt burns 5 s of fuel")
	check(s.craft("iron", ctx), "second smelt with 2 s left")
	check(Readiness.reason(s, "iron", ctx) == "Lisa jaama kütust.", "fuel ran out")
	return true


func test_capacity_changes_with_menu_open() -> bool:
	var pair := fresh("C1")
	var s = pair[0]
	var ctx: Dictionary = pair[1]
	var m = MenuModel.new(s, ctx)
	check(m.row(0).ready, "C1 fibre row starts ready")
	s.bag["herbs"] = 2
	check(m.row(0).ready, "row has not refreshed yet")
	var before: Dictionary = s.snapshot()
	var result: Dictionary = m.confirm()
	check(not result.crafted and result.reason == Readiness.FULL_BAG, "confirm rechecks and blocks")
	check(same(s.snapshot(), before), "blocked confirm pays nothing")
	check(m.row(0).reason == Readiness.FULL_BAG and m.details().reason == Readiness.FULL_BAG, "row and details now show the confirm result")

	s.move_to_chest("stone", 20)
	check(not m.row(0).ready, "row still shows the older answer")
	result = m.confirm()
	check(result.crafted, "confirm after freeing room crafts")
	check(int(s.bag.fiber) == 3, "exactly one craft")
	check(m.selected_id() == "fiber", "focus stays on fibre")

	var c2 := fresh("C2")
	var m2 = MenuModel.new(c2[0], c2[1])
	check(not m2.row(0).ready, "C2 blocked at 20 slots")
	c2[0].slots = 25
	check(m2.confirm().crafted, "bag upgrade to 25 slots while open lets confirm craft")
	return true


func test_full_stack() -> bool:
	var s = MockState.new()
	s.bag = {"stone": 360, "roast": 20, "meat": 2}
	s.fuel = {"fire": 60.0, "furnace": 0.0}
	var ctx := {"near": ["fire"], "chest": true}
	check(Readiness.reason(s, "roast", ctx) == Readiness.FULL_BAG, "21 roast needs a new slot")
	s.bag.roast = 19
	check(Readiness.reason(s, "roast", ctx) == "", "20 roast fills the stack")
	s.bag = {"stone": 300, "meat": 1, "carrot": 1, "potato": 1, "herbs": 1, "water": 1}
	check(MockState.used_slots(s.bag) == 20, "stew case starts at 20 slots")
	check(Readiness.reason(s, "stew", ctx) == "", "stew frees five slots and needs one")
	return true


func test_crafted_limit() -> bool:
	var pair := fresh("Algus")
	var s = pair[0]
	s.bag["fiber"] = 1
	s.tools = ["pickaxe"]
	check(Readiness.reason(s, "pickaxe", pair[1]) == "Juba olemas", "fixture reports an owned tool as a prerequisite, as browser 0.6 does")
	var spy = SpyState.new()
	spy.reason_text = ""
	spy.craft_ok = false
	check(Readiness.reason(spy, "pickaxe", {}) == Readiness.FULL_BAG, "a limit that only can_craft knows shows the full-bag text (question for Codex)")
	return true


func test_one_shared_result() -> bool:
	var places := [["bench"], ["fire"], ["furnace"], []]
	var combos := 0
	for name in Scenarios.ORDER:
		for near in places:
			for lit in [false, true]:
				var s = MockState.new()
				Scenarios.apply(s, name)
				s.fuel = {"fire": 60.0 if lit else 0.0, "furnace": 60.0 if lit else 0.0}
				var ctx := {"near": near, "chest": true}
				var m = MenuModel.new(s, ctx)
				for c in MenuModel.CATEGORIES.size():
					m.category = c
					for i in m.ids().size():
						m.set_focus(i)
						var row: Dictionary = m.row(i)
						var d: Dictionary = m.details()
						var direct := Readiness.reason(s, row.id, ctx)
						combos += 1
						check(row.reason == d.reason and d.reason == direct, "%s %s %s: row, details and module agree" % [name, near, row.id])
						if not row.ready:
							var before: Dictionary = s.snapshot()
							var result: Dictionary = m.confirm()
							check(result.reason == direct and not result.crafted, "%s %s %s: confirm gives the same reason" % [name, near, row.id])
							check(same(s.snapshot(), before), "%s %s %s: blocked confirm pays nothing" % [name, near, row.id])
	check(combos == 7 * 4 * 2 * 8, "covered %d recipe states" % combos)
	return true


func test_scope_craft_cook_smelt_only() -> bool:
	var stations := []
	for c in MenuModel.CATEGORIES:
		stations.append_array(c.stations)
	for r in MockState.RECIPES:
		check(stations.has(r.station), "%s belongs to crafting, cooking or smelting" % r.id)
		check(not r.has("build") and not r.has("service"), "%s is not a build or home recipe" % r.id)
	return true


# ------------------------------------------------------------ scene input

func _key(code: Key, pressed := true, echo := false) -> InputEventKey:
	var e := InputEventKey.new()
	e.physical_keycode = code
	e.pressed = pressed
	e.echo = echo
	return e


func _button(b: JoyButton, pressed := true) -> InputEventJoypadButton:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = pressed
	return e


func _axis(axis: JoyAxis, value: float) -> InputEventJoypadMotion:
	var e := InputEventJoypadMotion.new()
	e.axis = axis
	e.axis_value = value
	return e


func _scene():
	var scene = MenuScene.instantiate()
	root.add_child(scene)
	return scene


func _drop(scene) -> void:
	root.remove_child(scene)
	scene.free()


func test_scene_confirm_once_per_press() -> bool:
	var scene = _scene()
	scene.load_scenario("Algus")
	var s = scene.state
	check(scene.model.selected_id() == "fiber", "starts on fibre")
	check(scene.model.row(0).reason == Readiness.FULL_BAG, "Algus fibre is blocked by a full bag")
	var before: Dictionary = s.snapshot()
	scene.handle_event(_button(JOY_BUTTON_A))
	check(same(s.snapshot(), before), "A on a blocked recipe pays nothing")
	check(scene.model.message == Readiness.FULL_BAG, "A explains why")
	scene.handle_event(_button(JOY_BUTTON_A, false))
	scene.handle_event(_button(JOY_BUTTON_X))
	check(scene.model.selected_id() == "fiber", "freeing room keeps focus on fibre")
	check(scene.model.row(0).ready, "row turns ready after room is freed")
	scene.handle_event(_button(JOY_BUTTON_A))
	check(int(s.bag.get("fiber", 0)) == 3, "one A press crafts once")
	scene.handle_event(_button(JOY_BUTTON_A, false))
	check(int(s.bag.get("fiber", 0)) == 3, "A release does nothing")
	scene.handle_event(_key(KEY_ENTER))
	check(int(s.bag.get("fiber", 0)) == 6, "one Enter press crafts once")
	scene.handle_event(_key(KEY_ENTER, true, true))
	scene.handle_event(_key(KEY_ENTER, true, true))
	check(int(s.bag.get("fiber", 0)) == 6, "held Enter repeats do not craft")
	scene.handle_event(_key(KEY_ENTER, false))
	scene.handle_event(_key(KEY_SPACE))
	check(int(s.bag.get("fiber", 0)) == 9 and int(s.chest.get("herbs", 0)) == 0, "Space crafts once with the chest herb after the bag ran out")
	scene.handle_event(_key(KEY_SPACE, false))
	var spent: Dictionary = s.snapshot()
	scene.handle_event(_key(KEY_SPACE))
	check(same(s.snapshot(), spent) and scene.model.message == "Puudu: 1 Maitsetaim", "out of herbs: Space explains, no craft")
	check(scene.model.selected_id() == "fiber", "focus never left fibre")
	_drop(scene)
	return true


func test_scene_controller_focus() -> bool:
	var scene = _scene()
	scene.load_scenario("Algus")
	var s = scene.state
	var before: Dictionary = s.snapshot()
	scene.handle_event(_button(JOY_BUTTON_DPAD_DOWN))
	check(scene.model.index() == 1, "D-pad down moves one row")
	scene.handle_event(_button(JOY_BUTTON_DPAD_DOWN, false))
	scene.handle_event(_button(JOY_BUTTON_DPAD_UP))
	scene.handle_event(_button(JOY_BUTTON_DPAD_UP, false))
	check(scene.model.index() == 0, "D-pad up moves back")

	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.39))
	check(scene.model.index() == 0, "stick below 0.40 does not move focus")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.41))
	check(scene.model.index() == 1, "stick past 0.40 moves once")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.7))
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.9))
	check(scene.model.index() == 1, "further stick motion is not a new step")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.1))
	check(scene._hold_dir == 0, "stick back under 0.40 ends the hold")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, -0.6))
	check(scene.model.index() == 0, "stick up moves once")
	scene.handle_event(_axis(JOY_AXIS_LEFT_Y, 0.0))

	var steps: int = scene.step_count
	scene.handle_event(_key(KEY_S))
	check(scene.step_count == steps + 1, "held key steps at once")
	scene.tick(0.25)
	check(scene.step_count == steps + 1, "no repeat before 260 ms")
	scene.tick(0.02)
	check(scene.step_count == steps + 2, "first repeat at 260 ms")
	scene.tick(0.085)
	check(scene.step_count == steps + 3, "next repeat after 85 ms")
	scene.handle_event(_key(KEY_S, true, true))
	check(scene.step_count == steps + 3, "key echo is not an extra step")
	scene.handle_event(_key(KEY_S, false))
	scene.tick(1.0)
	check(scene.step_count == steps + 3, "release stops repeats")
	check(scene.model.index() == 2, "focus clamps at the last row")

	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 1.0))
	check(scene.model.category_id() == "cook", "RT opens the next category")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.8))
	check(scene.model.category_id() == "cook", "trigger noise is not a second switch")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_RIGHT, 0.0))
	scene.handle_event(_button(JOY_BUTTON_DPAD_DOWN))
	scene.handle_event(_button(JOY_BUTTON_DPAD_DOWN, false))
	check(scene.model.index() == 1, "cook focus moves on its own")
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 1.0))
	scene.handle_event(_axis(JOY_AXIS_TRIGGER_LEFT, 0.0))
	check(scene.model.category_id() == "craft" and scene.model.index() == 2, "LT returns to crafting with its focus kept")
	scene.handle_event(_key(KEY_E))
	scene.handle_event(_key(KEY_E, false))
	check(scene.model.category_id() == "cook" and scene.model.index() == 1, "E returns to cooking with its focus kept")
	check(same(s.snapshot(), before), "focus and category moves never craft or pay")
	_drop(scene)
	return true


func test_scene_mouse_inspects_only() -> bool:
	var scene = _scene()
	scene.load_scenario("C1")
	var s = scene.state
	var before: Dictionary = s.snapshot()
	var motion := InputEventMouseMotion.new()
	scene._on_row_input(motion, 2)
	check(scene.model.index() == 0, "hover does not move focus")
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	scene._on_row_input(click, 1)
	check(scene.model.index() == 1, "click selects the row")
	check(same(s.snapshot(), before), "click does not craft")
	_drop(scene)
	return true
