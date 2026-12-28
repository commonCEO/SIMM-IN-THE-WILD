extends SceneTree
## GAME-009 headless tests of the playable scene: everything goes through key, mouse and controller events, as from a real device.
## From gameplay/GAME-009 run (after one `godot --headless --path . --import`):
##   godot --headless --path . --script res://tests/run_demo_tests.gd [-- part of a test name]
## Exit code 0 when every check passes. A test that stops on a script error counts as failed.

const Main := preload("res://demo/main.tscn")
const Rules := preload("res://boss_rules.gd")
const Boss := preload("res://boss_world.gd")
const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Players := preload("res://fixtures/players.gd")

const TESTS := [
	"test_every_file_is_there",
	"test_the_d_pad_walks",
	"test_a_new_start_closes_the_sheet",
	"test_texts",
	"test_route_by_pad",
	"test_route_by_keyboard",
	"test_the_king_by_pad",
	"test_the_king_by_keyboard",
	"test_the_tree_by_pad",
	"test_the_tree_by_keyboard",
	"test_the_bushes_hold",
	"test_simm_is_in_the_window_on_the_way",
	"test_marks_are_where_the_rules_are",
	"test_many_marks_and_a_row",
	"test_the_arrow_from_every_room",
	"test_goals_after_the_present",
	"test_goal_with_a_full_bag",
	"test_hearts_lost_to_something_else",
	"test_words_after_lost_tries",
	"test_the_whole_hall_is_in_the_window",
	"test_signs_do_not_cover_each_other",
	"test_mouse",
	"test_pause_sheet",
	"test_calm_fight",
	"test_new_start_after_the_last_heart",
	"test_present_survives_a_reload",
	"test_encounter_off",
	"test_unplugged_pad",
	"test_in_and_out",
]

var failures: Array[String] = []
var checks := 0
var current := ""


## A test player whose presses become real events of this scene.
class Hands extends "res://fixtures/players.gd":
	var m
	var keys := false
	var _held := {}

	func _init(m_, kind_ := "child", seed_ := 1, keys_ := false) -> void:
		super(m_.w, kind_, seed_)
		m = m_
		keys = keys_

	func _key(code: int, down: bool) -> void:
		if _held.get(code, false) == down: return
		_held[code] = down
		var e := InputEventKey.new()
		e.physical_keycode = code as Key
		e.keycode = code as Key
		e.pressed = down
		m.use(e)

	func _pad(b: int, down: bool) -> void:
		if _held.get(b, false) == down: return
		_held[b] = down
		var e := InputEventJoypadButton.new()
		e.button_index = b as JoyButton
		e.pressed = down
		m.use(e)

	func frame(buttons := [], way := Vector2.ZERO, dt := DT) -> Array:
		if keys:
			_key(KEY_D, way.x > 0.38)
			_key(KEY_A, way.x < -0.38)
			_key(KEY_S, way.y > 0.38)
			_key(KEY_W, way.y < -0.38)
			_key(KEY_SPACE, 2 in buttons)
			_key(KEY_E, 0 in buttons)
			_key(KEY_ESCAPE, 9 in buttons)
		else:
			for a in [[JOY_AXIS_LEFT_X, way.x], [JOY_AXIS_LEFT_Y, way.y]]:
				var e := InputEventJoypadMotion.new()
				e.axis = a[0]
				e.axis_value = a[1]
				m.use(e)
			for b in [[JOY_BUTTON_A, 0], [JOY_BUTTON_X, 2], [JOY_BUTTON_START, 9]]: _pad(b[0], b[1] in buttons)
		m.tick(dt)
		w = m.w
		events.append_array(m.events)
		return m.events


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var t0 := Time.get_ticks_msec()
	var only := ""
	for a in OS.get_cmdline_user_args(): only = a
	var ran := 0
	for t in TESTS:
		if only != "" and not t.contains(only): continue
		current = t
		ran += 1
		var n := failures.size()
		var done = await call(t)
		if not (done is bool and done): failures.append("%s: stopped before its end" % t)
		print("PASS " if failures.size() == n else "FAIL ", t)
		for c in root.get_children(): c.queue_free()
		await process_frame
	for f in failures.slice(0, 40): print("  FAILED ", f)
	print("%d tests, %d checks, %d failures, %.1f s" % [ran, checks, failures.size(), (Time.get_ticks_msec() - t0) / 1000.0])
	quit(0 if failures.is_empty() and ran > 0 else 1)


func check(ok: bool, what: String) -> void:
	checks += 1
	if not ok and failures.size() < 400: failures.append("%s: %s" % [current, what])


func scene(size := Vector2i(1600, 900), id := "lavatron"):
	root.size = size
	var m = Main.instantiate()
	m.id = id
	root.add_child(m)
	await process_frame
	m.auto = false
	m.sounds.on = false
	return m


func texts_on(m) -> Array:
	var out := [m.hud.v.goal.text if m.hud.v.goal != null else ""]
	if m.hud.v.prompt != null: out.append(m.hud.v.prompt.text)
	if m.hud.v.banner != null: out.append(m.hud.v.banner.title)
	out.append(m.bar.v.words)
	return out


# ------------------------------------------------------------------------------------------------

## Every file that a script or a data file names is in the package. A missing picture is only a line in the log otherwise.
func test_every_file_is_there() -> bool:
	var r := RegEx.create_from_string("res://[A-Za-z0-9_/]+\\.(png|jpg|glb|gdshaderinc|gdshader|gd|json|ttf|tscn|wav|ogg)")
	var n := 0
	for dir in ["res://", "res://demo/", "res://ui/", "res://grove/", "res://data/"]:
		for f in DirAccess.get_files_at(dir):
			if not f.get_extension() in ["gd", "json", "gdshader", "tscn"]: continue
			for hit in r.search_all(FileAccess.get_file_as_string(dir + f)):
				n += 1
				check(ResourceLoader.exists(hit.get_string()) or FileAccess.file_exists(hit.get_string()), "%s%s names %s" % [dir, f, hit.get_string()])
	var scenes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/scenes.json")).scenes
	for id in scenes:
		for x in ["", "_cool", "_glow"]: check(ResourceLoader.exists("res://assets/%s%s" % [scenes[id].model, x + ".png" if x else ".glb"]), "%s%s" % [id, x])
	check(n > 25, "%d names were read" % n)
	return true


func _pad(m, b: int, down: bool) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b
	e.pressed = down
	m.use(e)


func test_the_d_pad_walks() -> bool:
	var m = await scene(Vector2i(1600, 900), "tree")
	m.new_start(true)
	var ways := {JOY_BUTTON_DPAD_LEFT: Vector2.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2.RIGHT, JOY_BUTTON_DPAD_UP: Vector2.UP, JOY_BUTTON_DPAD_DOWN: Vector2.DOWN}
	for b in ways:
		m.w.state.player.x = 36.0 * 32.0
		m.w.state.player.y = 51.0 * 32.0
		_pad(m, b, true)
		for i in 30: m.tick(1.0 / 60.0)
		var moved := Vector2(m.w.state.player.x - 36.0 * 32.0, m.w.state.player.y - 51.0 * 32.0)
		check(moved.dot(ways[b]) > 40.0 and absf(moved.dot(ways[b].orthogonal())) < 1.0, "D-pad %d: %s" % [b, moved])
		check(not m.w.paused, "D-pad %d opens no sheet" % b)
		_pad(m, b, false)
		m.tick(1.0 / 60.0)
	_pad(m, JOY_BUTTON_START, true)
	m.tick(1.0 / 60.0)
	_pad(m, JOY_BUTTON_START, false)
	m.tick(1.0 / 60.0)
	check(m.w.paused and m.pause.visible, "Start opens the sheet")
	var at: float = m.w.state.player.y
	_pad(m, JOY_BUTTON_DPAD_DOWN, true)
	m.tick(1.0 / 60.0)
	_pad(m, JOY_BUTTON_DPAD_DOWN, false)
	m.tick(1.0 / 60.0)
	check(m.pause.at == 1 and m.w.state.player.y == at, "there the D-pad moves the choice")
	m.queue_free()
	return true


func test_a_new_start_closes_the_sheet() -> bool:
	var m = await scene(Vector2i(1600, 900), "lavatron")
	for key in [KEY_F5, KEY_F6, KEY_F8]:
		_pad(m, JOY_BUTTON_START, true)
		m.tick(1.0 / 60.0)
		_pad(m, JOY_BUTTON_START, false)
		m.tick(1.0 / 60.0)
		check(m.pause.visible, "the sheet is open")
		m._test_key(key)
		m.tick(1.0 / 60.0)
		check(not m.pause.visible and not m.w.paused, "key %d: the sheet is gone and the game runs" % key)
	m.queue_free()
	return true


func test_texts() -> bool:
	var m = await scene()
	var src := ""
	for f in ["demo/main.gd", "ui/boss_bar.gd", "ui/pause.gd"]: src += FileAccess.get_file_as_string("res://" + f)
	var r := RegEx.create_from_string("say\\(\"([a-z_]+)\"\\)")
	var used := {}
	for x in r.search_all(src): used[x.get_string(1)] = true
	for b in m.stage.scenes.keys().filter(func(x): return Players.defs().has(x)):
		for a in Players.defs()[b].attacks: check(m.texts.has("%s/warn_%s" % [b, a]), "warning of %s in words" % a)
		for g in Players.defs()[b].gift.items: used[g] = true
	for t in Combat.TOOLS: used["rod_name" if t == "rod" else t] = true
	for id in used:
		check(m.texts.has(id) or m.stage.scenes.keys().all(func(b): return m.texts.has(b + "/" + id)), "text for %s" % id)
	for id in m.texts:
		for l in ["et", "en"]:
			check(m.texts[id].get(l, "") != "", "%s in %s" % [id, l])
			check(m.texts[id][l].length() <= 60, "%s in %s is short" % [id, l])
	return true


## From the first step to the present. What the signs say belongs to what happens.
func _route(keys: bool, id := "lavatron") -> bool:
	var m = await scene(Vector2i(1600, 900), id)
	var def: Dictionary = Players.defs()[id]
	var h := Hands.new(m, "child", 3, keys)
	h.frame()
	var open: bool = def.where == "outside"
	check(m.hud.v.goal.text == m.say("goal_find" if open else "goal_enter"), "goal: go in")
	check(m.hud.v.arrow != null, "an arrow shows the entrance")
	check(h.walk_in(id), "the way to the hall can be walked")
	check(m.hud.v.goal.text == m.say("goal_cool"), "at the door of the hall: cool it down")
	check(m.stage.place == m.stage.scene.hall, "the hall is drawn")
	check(m.pad_on != keys, "the signs belong to the device in the hands")
	var seen := {}
	var t := 0.0
	while t < 200.0 and m.w.boss.mode != "won":
		h._play()
		t += h.DT
		for x in texts_on(m): seen[x] = true
		if m.w.boss.mode == "tired": check(m.hud.v.prompt != null and m.hud.v.prompt.key == "x", "tired: the sign shows the button")
		if m.w.boss.mode in ["warn", "strike", "tired"]: check(m.bar.v.on, "the bar is there in the fight")
	check(m.w.boss.mode == "won", "%s has calmed down" % id)
	for x in ["goal_cool", "wakes", "now", "half", "won"]: check(seen.has(m.say(x)), "the sign '%s' was shown" % x)
	check(seen.keys().any(func(x): return x in def.attacks.keys().map(func(a): return m.say("warn_" + a))), "the first warnings are said in words")
	for i in 30: h.frame()
	if open: check(m.stage.places[m.stage.place].bloom.visible, "flowers come for the friend")
	check(not m.bar.v.on, "no bar over a friend")
	check(m.hud.v.goal.text == m.say("goal_gift"), "goal: the present")
	var g: Vector2 = Rules.gift_at(def, m.w.boss)
	check(m.stage._gift.visible, "the present can be seen")
	h.walk_to(g, 40.0, 10.0)
	h.frame()
	check(m.hud.v.prompt != null and m.hud.v.prompt.key == "a" and m.hud.v.prompt.text == m.say("gift"), "the present says A")
	h.press(0)
	for x in def.gift.items: check(int(m.w.state.inventory.get(x, 0)) == int(def.gift.items[x]), "%s of the present is in the bag" % x)
	check(m.hud.v.rows.size() == 2 and m.hud.v.flying.size() == def.gift.items.values().reduce(func(a, b): return a + b), "both things are shown on their way to the bag")
	check(not m.stage._gift.visible, "the present is gone from the floor")
	h.press(0)
	for i in 60: h.press(0)
	for x in def.gift.items: check(int(m.w.state.inventory[x]) == int(def.gift.items[x]), "there is no second present")
	check(m.hud.v.goal.text == m.say("goal_done"), "goal: a friend")
	print("    %s, %s: %.0f s in the hall, hearts left %d" % [id, "keys" if keys else "pad", t, int(m.w.state.health)])
	return true


func test_route_by_pad() -> bool:
	return await _route(false)


func test_route_by_keyboard() -> bool:
	return await _route(true)


func test_the_king_by_pad() -> bool:
	return await _route(false, "king")


func test_the_king_by_keyboard() -> bool:
	return await _route(true, "king")


func test_the_tree_by_pad() -> bool:
	return await _route(false, "tree")


func test_the_tree_by_keyboard() -> bool:
	return await _route(true, "tree")


## In the open the bushes are the walls: Simm slides along them, never stands in them and can walk everywhere else.
func test_the_bushes_hold() -> bool:
	var m = await scene(Vector2i(1600, 900), "tree")
	var h := Hands.new(m, "child", 2)
	var r := RandomNumberGenerator.new()
	r.seed = 5
	m.w.boss_options = {"calm": true}
	var seen := {}
	var way := Vector2.RIGHT
	for i in 9000:
		if i % 45 == 0: way = Vector2.from_angle(r.randf() * TAU)
		h.frame([], way)
		check(m._free(h.pos().x, h.pos().y), "Simm stands on free ground, %s" % (h.pos() / 32.0))
		seen[Vector2i(h.pos() / 64.0)] = true
	check(seen.size() > 20, "Simm gets around (%d places)" % seen.size())
	for t in m.stage.scene.way: check(m._free(t[0] * 32.0, t[1] * 32.0), "the way is free")
	check(m._free(Rules.place(m.w.boss_defs.tree.door).x, Rules.place(m.w.boss_defs.tree.door).y), "the new start is on free ground")
	return true


## In the open the way comes from the side: Simm is in the window at every step, and so are the first metres of the way.
func test_simm_is_in_the_window_on_the_way() -> bool:
	for size in [Vector2i(1600, 900), Vector2i(1024, 768)]:
		var m = await scene(size, "tree")
		m.new_start(false)
		var h := Hands.new(m, "child", 2)
		var least := 999.0
		for t in m.stage.scene.way + [[36.0, 50.5]]:
			var to := Vector2(t[0], t[1]) * 32.0
			var n := 0
			while h.pos().distance_to(to) > 6.0 and n < 600:
				h.frame([], (to - h.pos()).normalized())
				n += 1
				var p: Vector2 = m.stage.screen(m.stage.simm.position)
				var u: float = m.hud.u()
				least = minf(least, minf(minf(p.x, size.x - p.x), minf(p.y, size.y - 110.0 * u - p.y)))
				check(not Rect2(0, 0, 350 * u, 185 * u).has_point(p), "%s: no sign lies over Simm (%s)" % [size, p])
			check(n < 600, "%s can be reached" % [t])
		check(least > 40.0, "%s: Simm stays in the window (%.0f px from the edge)" % [size, least])
		m.queue_free()
		await process_frame
	return true


func test_marks_are_where_the_rules_are() -> bool:
	return await _marks("lavatron") and await _marks("king") and await _marks("tree")


func _marks(id: String) -> bool:
	var kinds := {}
	for hands in 4:                                         # several players, so that every shape of the boss comes
		if kinds.size() == 2: break
		var m = await scene(Vector2i(1600, 900), id)
		m.new_start(true)
		var h := Hands.new(m, "child", 5 + hands)
		var t := 0.0
		while t < 120.0 and m.w.boss.mode != "won":
			h._play()
			t += h.DT
			var want: Array = Rules.marks(m.w.boss).shapes
			# a place that is over, or whose warning a swing has ended, is pale and fades: it does not count
			var shown: Array = m.stage._marks.filter(func(n): return n.visible and (m.w.boss.mode == "strike" or n.material_override.get_shader_parameter("gone") < 0.5))
			check(shown.size() == want.size(), "%d marks for %d shapes" % [shown.size(), want.size()])
			if shown.size() != want.size(): continue
			for i in want.size():
				var s: Dictionary = want[i]
				kinds[s.kind] = true
				var c: Vector3 = m.stage.at(s.x, s.y) if s.kind == "circle" else m.stage.at((s.x + s.x2) / 2.0, (s.y + s.y2) / 2.0)
				check(Vector2(shown[i].position.x - c.x, shown[i].position.z - c.z).length() < 0.02, "the mark lies on its shape")
				if m.w.boss.mode == "strike" and Rules.strikes(s, m.w.boss.t, float(m.w.boss_defs[id].attacks[m.w.boss.attack].strike)):
					check(shown[i].material_override.get_shader_parameter("gone") < 0.01, "a place that can still hurt is not pale")
		m.queue_free()
		await process_frame
	check(kinds.size() == 2, "%s: rings and strips were seen" % id)
	return true


## More places than Lavatron uses, and places that strike one after the other: every one is shown for as long as it can hurt.
func test_many_marks_and_a_row() -> bool:
	for kind in ["drops", "row"]:
		var m = await scene()
		m.new_start(true)
		var d: Dictionary = m.w.boss_defs.lavatron.duplicate(true)
		d.attacks.drops = {"shape": "drops", "n": 6, "r": 24, "near": 40, "far": 170, "gap": 14, "warn": 1.5, "strike": 0.25, "hearts": 1} if kind == "drops" else \
			{"shape": "row", "n": 9, "first": 40, "r": 16, "gap": 30, "step": 0.12, "warn": 1.5, "strike": 0.25, "hearts": 1}
		d.stages[0].pattern = ["drops"]
		check(Rules.check(d).is_empty(), "the changed record is a good one: %s" % [Rules.check(d)])
		m.w.boss_defs.lavatron = d
		var h := Hands.new(m)
		m.w.state.player.x = 51.0 * 32
		m.w.state.player.y = 13.5 * 32
		m.w.boss.mode = "pause"
		m.w.boss.d = 0.05
		var most := 0
		var jumped := 0
		var free: int = m.stage._pool.size()
		for i in 200:
			m.w.invulnerable = 1.0
			h.frame()
			var got: Dictionary = Rules.marks(m.w.boss)
			most = maxi(most, got.shapes.size())
			var shown: Array = m.stage._marks.filter(func(n): return n.visible)
			var can: int = got.shapes.filter(func(s): return not got.strike or got.t < float(s.get("after", 0.0)) + 0.24).size()
			if got.shapes.size(): check(shown.size() >= can and shown.size() <= got.shapes.size(), "%s: %d places shown, %d can still hurt" % [kind, shown.size(), can])
			jumped = maxi(jumped, free - m.stage._pool.size())
		check(most == 6 if kind == "drops" else most > 3, "%s: %d places at once" % [kind, most])
		check(jumped > 20, "stones jump up in %s (%d)" % [kind, jumped])
		m.queue_free()
		await process_frame
	return true


## Simm stands anywhere in the cave and only follows the arrow.
func test_the_arrow_from_every_room() -> bool:
	var m = await scene()
	for tile in [[32, 24], [28.5, 19.5], [15, 29], [10, 34], [18, 48], [12, 53], [46, 47], [40, 53], [45, 41], [57, 28], [64, 33], [50.5, 24], [33, 47], [16.5, 38], [23, 28]]:
		m.new_start(true)
		var h := Hands.new(m, "child", 1)
		m.w.bats.clear()
		m.w.bats.append(m.w.boss_body)
		m.w.state.player.x = tile[0] * 32.0
		m.w.state.player.y = tile[1] * 32.0
		h.frame()
		var t := 0.0
		while t < 60.0 and not Boss._facing(m.w):
			m.w.invulnerable = 1.0
			var to: Vector2 = m._next(h.pos(), Vector2(m.w.boss.x, m.w.boss.y))
			check(m.hud.v.arrow != null or m.hud.v.prompt != null, "an arrow is there at %s" % [h.pos() / 32.0])
			h.frame([], (to - h.pos()).normalized())
			t += h.DT
		check(Boss._facing(m.w), "from %s the arrow leads to the hall (%.1f s, stopped at %s)" % [tile, t, h.pos() / 32.0])
	return true


func test_goals_after_the_present() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m, "quick", 1)
	h.fight(120.0)
	for i in 300: h.frame()
	h.walk_to(Rules.gift_at(m.w.boss_defs.lavatron, m.w.boss), 40.0, 10.0)
	h.press(0)
	h.walk_to(Vector2(56.5, 17.0) * 32.0)
	check(m.hud.v.goal.text == m.say("goal_done"), "a friend")
	check(m.hud.v.arrow != null, "the arrow leads out")
	var t := 0.0
	while t < 40.0 and h.pos().distance_to(Vector2(32, 29) * 32.0) > 30.0:
		m.w.invulnerable = 1.0
		h.frame([], (m._next(h.pos(), Vector2(32, 29) * 32.0) - h.pos()).normalized())
		t += h.DT
	h.press(0)
	check(not m.w.state.inCave, "out by the arrow after %.0f s" % t)
	h.frame()
	check(m.hud.v.goal.text == m.say("goal_done") and m.hud.v.arrow == null, "outside nothing sends Simm in again")
	return true


func test_goal_with_a_full_bag() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m, "quick", 1)
	h.fight(120.0)
	for i in 300: h.frame()
	var n := 0
	while Combat.add_item(m.w.state, "wood", 1) and n < 9999: n += 1
	h.walk_to(Rules.gift_at(m.w.boss_defs.lavatron, m.w.boss), 40.0, 10.0)
	h.press(0)
	check(m.hud.v.rows.any(func(r): return r.text == m.say("full")), "the bag is full")
	for i in 400: h.frame()
	check(m.hud.v.goal.text == m.say("goal_room"), "the goal goes on saying so: %s" % m.hud.v.goal.text)
	Region.exit_cave(m.w)
	h.frame()
	check(m.hud.v.goal.text == m.say("goal_room"), "outside too")
	m.w.state.inventory.wood = 1
	h.walk_to(Players.mouth() + Vector2(150, 170))
	check(m.hud.v.goal.text == m.say("goal_gift") and m.hud.v.arrow != null, "with room in the bag the way back is shown")
	return true


func test_hearts_lost_to_something_else() -> bool:
	var m = await scene()
	var h := Hands.new(m)
	h.walk_in()
	h.walk_to(Vector2(50.5, 28.4) * 32.0)
	m.w.invulnerable = 0.0
	Combat.damage_player(m.w, 0)
	m.w.bats.append({"x": h.pos().x + 6.0, "y": h.pos().y, "hp": 4.0, "phase": 0.0, "hit": 0, "caveKind": "volcano"})
	m.w.invulnerable = 0.0
	var before: float = m.w.state.health
	for i in 40: h.frame()
	check(m.w.state.health < before, "a bat bites")
	check(m.hud.v.rows.any(func(r): return r.text == m.say("bite")), "and it is said")
	m.w.invulnerable = 0.0
	m.w.state.health = 1
	var t := 0.0
	while m.w.death == null and t < 20.0:
		h.frame()
		t += h.DT
	check(m.w.death != null and m.hud.v.banner != null and m.hud.v.banner.title == m.say("camp"), "the last heart outside the hall: a friendly line")
	for i in 600: h.frame()
	check(m.w.death == null and m.w.state.health > 0, "and it goes on")
	return true


func test_words_after_lost_tries() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m)
	var said := []
	for n in 5:
		m.w.state.player.x = 56.5 * 32
		m.w.state.player.y = 15.0 * 32
		m.w.state.health = 1
		m.w.boss.mode = "pause"
		m.w.boss.d = 0.05
		var t := 0.0
		while not m.events.any(func(e): return e.type == "again") and t < 20.0:
			m.w.invulnerable = 0.0 if m.w.boss_rest == null else m.w.invulnerable
			h.frame()
			t += h.DT
			if m.w.boss_rest != null and not m.w.boss_rest.moved: check(m.hud.v.hearts == 0.0, "the hearts are empty until it is dark")
		said.append(m.hud.v.banner.sub)
		h.frame()
		check(m.hud.v.hearts == 5.0, "all hearts are back")
	check(said[0] == m.say("again_sub") and said[2] == m.say("again_sub"), "longer warnings are named while they grow")
	check(said[3] == m.say("again_calm") and said[4] == m.say("again_calm"), "then the calm fight: %s" % [said])
	return true


func _inside(r: Rect2, all: Rect2, what: String) -> void:
	if r.has_area(): check(all.grow(1.0).encloses(r), "%s is inside the window: %s in %s" % [what, r, all])


## The camera stands still in the hall: the whole floor is in the window, and no sign lies over a mark, wherever Simm stands.
func test_the_whole_hall_is_in_the_window() -> bool:
	for id in ["lavatron", "king", "tree"]:
		var m = await scene(Vector2i(1600, 900), id)
		m.new_start(true)
		var h := Hands.new(m, "child", 4)
		var room := Rules.hall(m.w.boss_defs[id])
		var free := Rect2(0, 0, 1600, 900 - 200 * m.hud.u())
		var under := 0
		var n := 0
		for x in 5:
			for y in 4:
				m.w.boss = Rules.open(m.w.boss_defs[id], Boss.record(m.w, id), 3)
				m.w.boss.mode = "pause"
				m.w.boss.d = 0.05
				m.w.boss.stage = m.w.boss_defs[id].stages.size() - 1
				m.w.boss.step = {"lavatron": (x + y) % 2, "king": 0, "tree": 1}[id]
				m.w.state.player.x = room.position.x + 20.0 + (room.size.x - 40.0) * x / 4.0
				m.w.state.player.y = room.position.y + 20.0 + (room.size.y - 40.0) * y / 3.0
				m.w.invulnerable = 9.0
				for i in 60: h.frame()
				await process_frame
				if x + y == 0:
					for c: Vector2 in [room.position, room.end, Vector2(room.position.x, room.end.y), Vector2(room.end.x, room.position.y)]:
						check(free.grow(12.0).has_point(m.stage.screen(m.stage.at(c.x, c.y))), "%s: corner %s of the hall is in the window" % [id, c / 32.0])
				check(free.has_point(m.stage.screen(m.stage.simm.position)), "%s: Simm is in the window" % id)
				check(m.w.boss.mode == "warn", "a mark is shown")
				check(m.hud.v.prompt == null, "no sign over the floor while a warning runs")
				for s in Rules.marks(m.w.boss).shapes:
					if s.kind != "circle": continue
					n += 1
					var p: Vector2 = m.stage.screen(m.stage.at(s.x, s.y))
					if m.bar.rect.has_point(p) or m.bar.words.has_point(p): under += 1
		check(n > 20 and under == 0, "%s: the middle of no ring is under a sign (%d of %d)" % [id, under, n])
		m.queue_free()
		await process_frame
	return true


func test_signs_do_not_cover_each_other() -> bool:
	return await _signs("lavatron") and await _signs("king") and await _signs("tree")


func _signs(id: String) -> bool:
	for size in [Vector2i(1600, 900), Vector2i(1280, 800), Vector2i(2560, 1080), Vector2i(1024, 768)]:
		for lang in ["et", "en"]:
			var m = await scene(size, id)
			m.lang = lang
			m.new_start(true)
			var h := Hands.new(m, "beginner", 2)
			var n := 0
			var got := {}
			while n < 2600 and m.w.boss.mode != "won":
				h._play()
				n += 1
				if n % 13: continue
				await process_frame
				var all := Rect2(Vector2.ZERO, m.hud.size)
				var q: Dictionary = m.hud.rects
				var what := id + " %dx%d %s %s" % [size.x, size.y, lang, m.w.boss.mode]
				_inside(m.bar.rect, all, "bar " + what)
				for x in q:
					if (q[x] as Rect2).has_area(): got[x] = true
				if m.bar.rect.has_area(): got.boss_bar = true
				for x in ["prompt", "goal", "banner", "hearts"]: _inside(q.get(x, Rect2()), all, x + " " + what)
				if m.hud.v.prompt != null and m.bar.rect.has_area():
					var over: Rect2 = m.bar.rect.intersection(q.get("prompt", Rect2()))
					check(over.get_area() < 0.04 * m.bar.rect.get_area(), "the sign does not hide the bar, %s: %s, %s" % [what, over, m.hud.v.prompt.text])
				if m.bar.words.has_area():
					got.words = true
					_inside(m.bar.words, all, "words " + what)
				for r: Rect2 in [m.bar.rect, m.bar.words]:
					if not r.has_area(): continue
					for x in ["goal", "hearts", "sky"]: check(not r.intersects(q.get(x, Rect2())), "bar and words leave the %s free, %s" % [x, what])
					if m.hud.v.heads.has("boss") and size.x / float(size.y) > 1.5: check(not r.intersects(m.hud.v.heads.boss), "bar and words leave the face free, " + what)
			for x in ["boss_bar", "words", "prompt", "goal", "banner", "hearts"]: check(got.has(x), "%s was drawn at all" % x)
			m.queue_free()
			await process_frame
	return true


func test_mouse() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m)
	m.w.state.player.x = 1808.0
	m.w.state.player.y = 470.0
	m.w.boss.mode = "tired"
	m.w.boss.d = 20.0
	h.frame()
	await process_frame
	var hp: float = m.w.boss.hp
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = m.stage.screen(m.stage.at(m.w.boss.x, m.w.boss.y))
	e.pressed = true
	m.use(e)
	m.tick(1.0 / 60.0)
	check(m.w.boss.hp == hp - 2.0, "a click on Lavatron is a swing (%s)" % m.w.boss.hp)
	e.pressed = false
	m.use(e)
	m.tick(0.5)
	e.pressed = true
	e.position = m.hud.touch("tool2").get_center()
	m.use(e)
	check(m.w.tool == 2, "a click on a tool takes it")
	check(m.w.boss.hp == hp - 2.0, "and does not swing")
	check(m.stage.floor_at(m.stage.screen(m.stage.at(1700.0, 400.0))).distance_to(Vector2(1700, 400)) < 0.5, "the pointer finds the floor")
	return true


func test_pause_sheet() -> bool:
	for keys in [false, true]:
		var m = await scene()
		m.new_start(true)
		var h := Hands.new(m, "child", 1, keys)
		m.w.state.player.y = 470.0
		m.w.boss.mode = "tired"
		m.w.boss.d = 20.0
		h.frame()
		h.press(9)
		check(m.pause.visible and m.w.paused, "the sheet is open")
		var was: String = str(m.w.boss)
		for i in 60: h.frame([], Vector2(1, 0))
		check(str(m.w.boss) == was, "the world stands still")
		var down := func():
			if keys:
				h._key(KEY_DOWN, true)
				h._key(KEY_DOWN, false)
			else:
				h._pad(JOY_BUTTON_DPAD_DOWN, true)
				h._pad(JOY_BUTTON_DPAD_DOWN, false)
		down.call()
		h.press(0)
		check(m.calm and m.w.boss_options.calm, "calm fight is on")
		check(m.pause.rows[1].value == m.say("on"), "and says so")
		h.press(0)
		check(not m.calm, "and off again")
		down.call()
		h.press(0)
		check(m.lang == "en" and m.pause.rows[0].text == "Continue", "English")
		down.call()
		h.press(0)
		check(m.sounds.on, "sound")
		down.call()
		check(m.pause.at == 0, "after the last row comes the first")
		var hp: float = m.w.boss.hp
		h.frame([0])
		for i in 10: h.frame([0])
		check(not m.pause.visible and not m.w.paused, "closed")
		check(m.w.boss.hp == hp, "the press that closed the sheet does nothing else")
		h.frame()
		h.press(2)
		check(m.w.boss.hp < hp, "the next press works again")
		h.press(9)
		h.press(9)
		check(not m.w.paused, "the same button closes the sheet")
		m.queue_free()
		await process_frame
	return true


func test_calm_fight() -> bool:
	var m = await scene()
	m.new_start(true)
	m._menu("calm")
	var h := Hands.new(m, "beginner", 4)
	while m.w.boss.mode != "won" and h.now < 200000.0:
		h.now += 16.7
		m.w.invulnerable = 0.0
		h._play()
	check(m.w.boss.mode == "won", "a calm fight can be won")
	check(m.w.state.health == 5, "and takes no heart")
	return true


func test_new_start_after_the_last_heart() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m)
	m.w.state.player.y = 15.0 * 32
	m.w.state.health = 1
	m.w.boss.mode = "pause"
	m.w.boss.d = 0.05
	var types := []
	var dark := 0.0
	for i in 420:
		h.frame()
		types.append_array(m.events.map(func(e): return e.type))
		dark = maxf(dark, m.hud.v.fade)
	check("fall" in types and "again" in types, "the last heart leads to a new start")
	check(dark > 0.95, "the picture fades in between")
	check(m.w.state.health == 5 and m.w.death == null, "all hearts are back, no way to the camp")
	check(h.pos().distance_to(Vector2(56.5, 19.4) * 32.0) < 2.0, "Simm stands at the door")
	check(m.hud.v.fade == 0.0, "the picture is clear again")
	check(m.hud.v.banner != null and m.hud.v.banner.title == m.say("again"), "and a friendly line")
	check(m.stage.boss.mode == "sleep", "Lavatron sleeps")
	return true


func test_present_survives_a_reload() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m, "quick", 1)
	h.fight(120.0)
	for i in 300: h.frame()
	m._test_key(KEY_F9)
	h.w = m.w
	h.frame()
	check(m.w.boss.mode in Rules.DONE and Boss.record(m.w, "lavatron").gift == "waiting", "the present waits after a reload")
	check(m.stage._gift.visible and m.stage.boss.cool > 0.99, "and Lavatron is drawn cooled down")
	var g: Vector2 = Rules.gift_at(m.w.boss_defs.lavatron, m.w.boss)
	h.walk_to(g, 40.0, 10.0)
	h.press(0)
	check(int(m.w.state.inventory.get("star", 0)) == 2, "it can be taken")
	m._test_key(KEY_F9)
	h.w = m.w
	h.frame()
	check(not m.stage._gift.visible, "and does not come back")
	for i in 30: h.press(0)
	check(int(m.w.state.inventory.star) == 2, "only once")
	return true


func test_encounter_off() -> bool:
	var m = await scene()
	m._test_key(KEY_F10)
	var h := Hands.new(m)
	check(h.walk_in(), "the volcano can be entered without the encounter")
	h.walk_to(Vector2(56.5, 13.0) * 32.0, 6.0, 10.0)
	for i in 120: h.frame()
	check(m.w.boss.is_empty() and not m.stage.boss.visible and not m.bar.v.on, "no Lavatron, no bar")
	check(m.hud.v.arrow == null, "no arrow")
	check(not m.w.state.get("bosses", {}).has("lavatron"), "nothing in the save")
	return true


func test_unplugged_pad() -> bool:
	var m = await scene()
	m.new_start(true)
	var h := Hands.new(m)
	for i in 5: h.frame([], Vector2(1, 0))
	var x: float = m.w.state.player.x
	Input.joy_connection_changed.emit(0, false)
	for i in 30: m.tick(1.0 / 60.0)
	check(absf(m.w.state.player.x - x) < 0.01, "Simm does not walk on when the pad is unplugged")
	check(not m.pad_on, "the signs change to the keyboard")
	return true


func test_in_and_out() -> bool:
	var m = await scene()
	var h := Hands.new(m)
	for turn in 3:
		h.walk_to(Vector2(m.Region.VOLCANO.x, m.Region.VOLCANO.y + 40.0))
		h.press(0)
		check(m.w.state.inCave and m.stage.place == m.stage.scene.hall, "in, %d" % turn)
		for i in 40: h.frame()
		check(m.hud.v.prompt != null and m.hud.v.prompt.text == m.say("leave") or h.walk_to(Vector2(32, 28.4) * 32.0), "the way out is near")
		h.walk_to(Vector2(32.0 * 32, 29.3 * 32), 8.0, 5.0)
		h.frame()
		check(m.hud.v.prompt != null and m.hud.v.prompt.text == m.say("leave"), "the sign at the way out")
		h.press(0)
		check(not m.w.state.inCave and m.stage.place == m.stage.scene.entrance, "out, %d" % turn)
		for i in 40: h.frame()
	for i in 600: h.frame([], Vector2(1, 1))
	check(absf(h.pos().x - m.Region.VOLCANO.x) < 216.0, "the demo has edges")
	return true
