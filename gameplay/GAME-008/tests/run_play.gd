extends SceneTree
## GAME-008: the playable clearing, played without a picture by controller, keyboard and mouse events.
## From gameplay/GAME-008 run (after one --import):
##   godot --headless --path . --script res://tests/run_play.gd
## Words after "--" run only the tests with one of them in the name: ... run_play.gd -- moss calm
## Exit code 0 when every check passes. A test that stops on a script error counts as failed.

const Yard := preload("res://yard.gd")
const Robot := preload("res://demo/robot.gd")
const Kit := preload("res://ui/kit.gd")

const SHAPES := [Vector2i(1920, 1080), Vector2i(1280, 720), Vector2i(1024, 768), Vector2i(2560, 1080)]     # windows the signs are looked at in

const TESTS := [
	"test_whole_way_by_controller",
	"test_title_hides_nobody", "test_simm_stays_in_the_picture",
	"test_people_stand_as_in_the_painting",
	"test_first_pickaxe_by_mouse_alone",
	"test_keyboard",
	"test_mouse_on_the_ground",
	"test_holding_a",
	"test_tools_choose_themselves",
	"test_full_bag_loses_nothing",
	"test_heads_go_up_in_a_talk",
	"test_flowers_leave_the_smile_free",
	"test_preview_starts_on_free_ground",
	"test_a_row_waits_for_simm",
	"test_build_lift_and_take_apart",
	"test_put_back_where_somebody_stands",
	"test_movements_end_with_their_thing",
	"test_rubble_leaves_the_boots_free",
	"test_chest_bed_and_furnace",
	"test_tapping_a_all_the_time", "test_windows_stop_the_clearing",
	"test_cards_wait_for_their_turn",
	"test_night",
	"test_moss_touch", "test_moss_hits_and_tuft", "test_moss_and_light", "test_moss_no_hearts_left", "test_calm_night_switch",
	"test_light_goes_on_while_building",
	"test_grass_lies_low_in_a_ring",
	"test_free_hands",
	"test_signs_leave_faces_free", "test_signs_can_be_read", "test_signs_in_three_sizes",
	"test_signs_can_be_hit_with_the_mouse",
	"test_trees_open_for_simm", "test_a_picked_bush_keeps_its_light",
	"test_the_corner_turns_clear",
	"test_nups_is_never_in_the_way",
	"test_goal_panel_tells_the_truth",
	"test_goals_page_starts_at_the_next_step",
	"test_new_adventure",
	"test_new_adventure_while_the_star_falls",
	"test_a_talk_ends_with_its_adventure",
	"test_english",
]


class Errors extends Logger:
	var errors := 0
	func _log_error(_f: String, _file: String, _line: int, _code: String, _why: String, _edit: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type != Logger.ERROR_TYPE_WARNING: errors += 1


var m
var _errors := Errors.new()
var _checks := 0
var _failures := 0
var _current := ""


func _initialize() -> void:
	OS.add_logger(_errors)
	process_frame.connect(_run, CONNECT_ONE_SHOT)


func _run() -> void:
	root.size = Vector2i(1920, 1080)
	m = load("res://demo/main.tscn").instantiate()
	m.manual = true
	root.add_child(m)
	await process_frame
	var only := OS.get_cmdline_user_args()      # words after "--": only the tests with one of them in the name
	var list := TESTS.filter(func(q): return only.is_empty() or Array(only).any(func(w): return w in q))
	for t in list:
		_current = t
		var before := _failures
		var logged := _errors.errors
		if t != TESTS[0] and not m.started: m._begin()
		if m.started: fresh()
		var finished = await call(t)
		check(finished == true, "ran to the end without a script error")
		check(_errors.errors == logged, "no error was logged (%d)" % (_errors.errors - logged))
		print("%s %s" % ["ok  " if _failures == before else "FAIL", t])
	print("GAME-008 play: %d tests, %d checks, %d failed" % [list.size(), _checks, _failures])
	quit(1 if _failures else 0)


func check(ok: bool, what: String) -> void:
	_checks += 1
	if ok: return
	_failures += 1
	print("  not ok in %s: %s" % [_current, what])


func same(a, b, what: String) -> void:
	check(a == b, "%s: got %s, wanted %s" % [what, str(a), str(b)])


# ================================================================ hands
func send(e: InputEvent) -> void:
	Input.parse_input_event(e)
	Input.flush_buffered_events()


func pad(b: int, on := true) -> void:
	var e := InputEventJoypadButton.new()
	e.button_index = b as JoyButton
	e.pressed = on
	send(e)


func tap(b: int, wait := 0.3) -> void:
	pad(b)
	pad(b, false)
	run(wait)


func key(k: Key, on := true) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = on
	send(e)


func type_key(k: Key, wait := 0.3) -> void:
	key(k)
	key(k, false)
	run(wait)


func click(at: Vector2, button := MOUSE_BUTTON_LEFT, wait := 0.1) -> void:
	var o := InputEventMouseMotion.new()
	o.position = at
	o.relative = Vector2(5, 5)
	send(o)
	for on in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = at
		e.button_index = button
		e.pressed = on
		send(e)
	run(wait)


func lean(way: Vector2) -> void:
	# the left stick
	for q in [[JOY_AXIS_LEFT_X, way.x], [JOY_AXIS_LEFT_Y, way.y]]:
		var e := InputEventJoypadMotion.new()
		e.axis = q[0]
		e.axis_value = q[1]
		send(e)


func walk_to(to: Vector2, limit := 3.0) -> void:
	for i in int(limit * 30.0):
		if m.pos.distance_to(to) < 0.05: break
		lean((to - m.pos).normalized())
		m.step(1.0 / 30)
	lean(Vector2.ZERO)


func lose_focus() -> void:
	# another window comes to the front. The scene listens to this only when no test steps it
	m.manual = false
	m._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	m.manual = true


func run(seconds: float) -> void:
	for i in ceili(seconds * 30.0): m.step(1.0 / 30)


func until(done: Callable, limit := 12.0) -> bool:
	for i in int(limit * 30.0):
		if done.call(): return true
		m.step(1.0 / 30)
	return done.call()


func draw() -> void:
	for i in 3: await process_frame


func fresh() -> void:
	# a new adventure through the same function that the menu uses
	if m.win.is_open(): m.win.close()
	m.fade = {"p": 0.0, "to": 0.0, "then": Callable()}
	if m.mode == "build": m._leave_build()
	m._close_talk()
	m.cards.clear()
	m._again()
	m.c.lang = "et"
	m.walked = 1.0
	run(0.1)


const PLACES := {"stone_b": Vector2(-0.40, 1.29), "berry_bush_b": Vector2(-1.23, 0.77), "oak_smith": Vector2(3.44, -4.17), "log_b": Vector2(1.48, 0.69), "log_c": Vector2(0.71, 1.29)}

func the(asset: String) -> String:
	# the key of the thing that a test means
	return m.world.yard.near(asset, PLACES[asset])


func beside(id: String) -> void:
	# Simm stands where this thing can be used
	m.pos = m.world.yard.stand(id, m.pos, m._there)
	m.world.people.simm.face(m.world.yard.things[id].at - m.pos)
	m.route.clear()
	m._aim()
	m.step(0.02)


func on_screen(id: String) -> Vector2:
	var at: Vector2 = m.world.yard.things[id].at
	return m.world.screen(Vector3(at.x, 0.05, at.y))


func texts() -> Array:
	return m.hud.v.rows.map(func(q): return q.text)


# ================================================================ tests
func test_title_hides_nobody() -> bool:
	# The first picture of the game is the clearing itself: no button and no word lies on Simm, Leina or Bronkings
	for s in SHAPES + [Vector2i(3840, 1080)]:
		root.size = s
		for saved in [false, true]:
			m._title(saved)
			await draw()
			var k: float = m.win.u()
			var taken := []
			for e in m.win.list:
				if e.k == "box": taken.append(Rect2(m.win.offset() + e.r.position * k, e.r.size * k))
				elif e.k == "logo": taken.append(Rect2(m.win.offset() + (e.at - Vector2(1.3, 0.6) * e.s) * k, Vector2(2.97, 1.2) * e.s * k))
			check(taken.size() >= 5, "the title has a name and buttons (%d)" % taken.size())
			for who in [["Simm", m.pos, 1.36], ["Leina", m.world.yard.things.leina.at, 1.70], ["Bronkings", m.world.yard.things.bronkings.at, 1.52]]:
				var feet: Vector2 = m.world.screen(Vector3(who[1].x, 0, who[1].y))
				var head: Vector2 = m.world.screen(Vector3(who[1].x, who[2], who[1].y))
				var body := Rect2(Vector2(feet.x, head.y), Vector2(0, feet.y - head.y)).grow_individual((feet.y - head.y) * 0.22, 0, (feet.y - head.y) * 0.22, 0)
				check(Rect2(Vector2.ZERO, Vector2(s)).encloses(body), "%s stands in the window %s" % [who[0], s])
				check(not taken.any(func(q): return q.intersects(body)), "nothing lies on %s in %s" % [who[0], s])
	root.size = Vector2i(1920, 1080)
	fresh()
	return true


func test_simm_stays_in_the_picture() -> bool:
	# Wherever Simm can walk, in every window: the feet and the whole head can be seen
	fresh()
	for s in SHAPES + [Vector2i(1440, 900), Vector2i(3840, 1080)]:
		root.size = s
		run(0.1)
		var out := []
		for i in Yard.EDGE.size():
			for j in 5:
				var p: Vector2 = Yard.EDGE[i].lerp(Yard.EDGE[(i + 1) % Yard.EDGE.size()], j / 5.0)
				m.world.people.simm.position = Vector3(p.x, 0, p.y)
				for q in [m.world.screen(Vector3(p.x, 0, p.y)), m.world.screen(m.world.people.simm.global_transform * Vector3(0, 1.44, 0))]:
					if not Rect2(Vector2.ZERO, Vector2(s)).has_point(q): out.append([p, q])
		check(out.is_empty(), "Simm stays in the picture in %s (%s)" % [s, out.slice(0, 2)])
	root.size = Vector2i(1920, 1080)
	fresh()
	return true


func test_people_stand_as_in_the_painting() -> bool:
	# Leina and Bronkings turn to Simm who comes near. On the title, and while Simm is far away, they stand as layout.json has them
	var yaw := {}
	for it in JSON.parse_string(FileAccess.get_file_as_string("res://layout.json")).items:
		if it.asset in ["leina", "bronkings"]: yaw[it.asset] = float(it.yaw)
	var off := func(id: String) -> float: return absf(rad_to_deg(angle_difference(m.world.people[id].yaw, deg_to_rad(yaw[id]))))
	same(yaw.size(), 2, "both are in the layout")
	for id in yaw:
		for title in [true, false]:
			fresh()
			var least := 40.0                    # the free place beside the person that turns them most
			for i in 16:
				var way := Vector2.RIGHT.rotated(i * TAU / 16)
				var turn: float = absf(rad_to_deg(angle_difference(atan2(way.x, way.y), deg_to_rad(yaw[id]))))
				if turn < least or not m.world.yard.free_at(m.world.yard.things[id].at + way * 0.62): continue
				least = turn
				m.pos = m.world.yard.things[id].at + way * 0.62
			run(1.0)
			check(off.call(id) > 30.0, "%s turns to Simm (%.0f degrees)" % [id, off.call(id)])
			if title: m._title(false)
			else: m.pos = Vector2(-2.0, 0.4)
			run(1.5)
			for q in yaw: check(off.call(q) < 0.5, "%s, %s: %.1f degrees away from the layout" % [q, "on the title" if title else "Simm is far away", off.call(q)])
	fresh()
	return true


func test_whole_way_by_controller() -> bool:
	same(m.mode, "title", "the game opens with the title")
	var r = Robot.new(m)
	var order := []
	var last := ""
	for i in 30 * 150:
		r.think(1.0 / 30)
		m.step(1.0 / 30)
		if r.goal != last:
			last = r.goal
			order.append(last)
		if last == "none" or m.c.s.day > 6: break
	same(order.slice(0, 10), ["pickaxe", "fire", "rest", "torch", "garden", "leina:plant", "leina:grow", "leina:pick", "leina:bring", order[9] if order.size() > 9 else ""], "the goals come one after another")
	check(m.c.s.helped.get("ranger", false), "Leina has the carrots")
	check(m.c.s.nups.friend, "Nups is a friend")
	var first := 0
	for k in r.press_for:
		if not k.begins_with("wish") and not k.begins_with("talk") and k != "none": first += r.press_for[k]
	check(first <= 45, "at most 45 presses from the title to the carrots (%d)" % first)
	check(order.any(func(q): return q.begins_with("wish")) or order.any(func(q): return q.begins_with("talk")), "afterwards every day has a small goal (%s)" % [order.slice(9)])
	var at := 0.0
	for e in r.log_:
		if e[1] == "done leina:bring": at = e[0]
	check(at > 20.0 and at < 90.0, "that takes a script %.0f seconds" % at)
	print("  presses %d to the carrots, %.0f s; first pickaxe %d presses, %.0f s" % [first, at, r.press_for.get("pickaxe", 0), r.log_[0][0]])
	r.stick(Vector2.ZERO)
	r.hold("a", false)
	return true


func test_first_pickaxe_by_mouse_alone() -> bool:
	# a child with a mouse: every click goes to something that glows or to the bright button
	var clicks := 0
	for step in 40:
		if m.c.s.tools.has("pickaxe"): break
		if m.win.is_open():
			await draw()
			var a = null
			for q in m.win.list:
				if q.k == "click" and q.id == "do": a = q
			if a == null: break
			click(m.win.offset() + (a.r as Rect2).get_center() * m.win.u())
			clicks += 1
			run(0.4)
			continue
		check(m.hud.v.arrow != null or m.target != "", "there is a sign for what to do")
		var id := ""
		var d := INF
		for q in m.wanted:
			var g: float = m.world.yard.gap(q, m.pos)
			if g < d:
				d = g
				id = q
		if id == "": break
		click(on_screen(id))
		clicks += 1
		until(func(): return m.win.is_open() or (m.errand == "" and m.busy.is_empty() and m.route.is_empty()), 8.0)
		run(0.1)
	check(m.c.s.tools.has("pickaxe"), "the pickaxe is made with the mouse alone")
	check(clicks <= 12, "at most 12 clicks (%d)" % clicks)
	same(m.pad, false, "the signs show the mouse")
	print("  clicks to the first pickaxe: %d" % clicks)
	return true


func test_keyboard() -> bool:
	var a: Vector2 = m.pos
	key(KEY_D)
	run(0.5)
	key(KEY_D, false)
	run(0.2)
	check(m.pos.x > a.x + 0.4 and absf(m.pos.y - a.y) < 0.35, "D walks to the right (%s to %s)" % [a, m.pos])
	same(m.pad, false, "keyboard signs")
	beside(the("stone_b"))
	same([m.target, m.hud.v.prompt.key], [the("stone_b"), "a"], "the sign at the stone")
	type_key(KEY_E, 0.7)
	same(m.c.have("stone"), 1, "E takes the stone")
	type_key(KEY_2)
	same(m.c.tool_id(), "axe", "2 is the axe")
	type_key(KEY_3)
	same(m.c.tool_id(), "axe", "3 is still empty")
	check(m.hud.v.rows.size() > 0 and m.hud.v.rows[-1].bad, "and the screen says so")
	for k in [KEY_TAB, KEY_I]:
		type_key(k)
		same([m.win.is_open(), m.win.ui.page], [true, "bag"], "the bag opens")
		type_key(KEY_ESCAPE)
		same(m.win.is_open(), false, "Esc closes it")
	type_key(KEY_ESCAPE)
	same(m.win.ui.page if m.win.is_open() else "", "pause", "Esc is the pause when nothing is open")
	type_key(KEY_ESCAPE)
	type_key(KEY_B)
	same(m.win.is_open(), true, "B opens what can be built")
	type_key(KEY_BACKSPACE)
	return true


func test_mouse_on_the_ground() -> bool:
	var to := Vector2.INF
	for i in 32:
		var q: Vector2 = m.pos + Vector2.RIGHT.rotated(i * TAU / 32) * 1.2
		if to == Vector2.INF and m.world.yard.free_at(q) and m._under(m.world.screen(Vector3(q.x, 0, q.y))) == "": to = q
	check(to != Vector2.INF, "there is bare ground to click on")
	click(m.world.screen(Vector3(to.x, 0, to.y)))
	until(func(): return m.route.is_empty())
	check(m.pos.distance_to(to) < 0.15, "Simm walks to the place that was clicked (%s)" % m.pos)
	click(on_screen(the("berry_bush_b")))
	until(func(): return m.c.have("berries") > 0)
	check(m.c.have("berries") >= 3, "a click on a bush goes there and picks the berries")
	click(on_screen("tent"))
	until(func(): return m.win.is_open() and m.win.ui.page == "card")
	same([m.c.s.day, m.win.ui.page], [2, "card"], "a click on the tent goes there and sleeps")
	run(0.7)
	click(Vector2(5, 5), MOUSE_BUTTON_RIGHT, 0.4)
	same(m.win.is_open(), false, "the right button closes the morning card")
	click(Vector2(300, 500), MOUSE_BUTTON_WHEEL_DOWN)
	same(m.c.tool_id(), "axe", "the wheel takes the next tool")
	return true


func test_holding_a() -> bool:
	# one long press is enough for a tree
	beside(the("oak_smith"))
	pad(JOY_BUTTON_A)
	until(func(): return m.c.have("wood") > 0, 6.0)
	pad(JOY_BUTTON_A, false)
	same(m.c.have("wood"), 5, "a tree gives 5 wood after 3 hits of one long press")
	same(m._there(the("oak_smith")), false, "the tree is down")
	check(m.world.other[the("oak_smith")].visible, "a stump is left")
	run(1.4)
	check(not m.world.nodes[the("oak_smith")].visible, "the tree is gone after its fall")
	return true


func test_tools_choose_themselves() -> bool:
	beside("boulder")
	same([m.hud.v.prompt.key, m.hud.v.prompt.get("pic", "")], ["", "pickaxe"], "without a pickaxe the sign shows what is missing")
	tap(JOY_BUTTON_A)
	same([m.c.have("stone"), m.hud.v.rows[-1].bad], [0, true], "A says it too and nothing happens")
	m.c.s.tools.append("pickaxe")
	m.c.s.tool = 0
	m.step(0.02)
	same(m.hud.v.prompt.key, "a", "with a pickaxe the sign has a button")
	for i in 3: tap(JOY_BUTTON_A, 0.8)
	same([m.c.tool_id(), m.c.have("stone")], ["pickaxe", 4], "the pickaxe comes into the hand by itself, 3 hits give 4 stone")
	return true


func test_full_bag_loses_nothing() -> bool:
	for i in m.c.s.slots: m.c.s.bag["x%d" % i] = 1
	beside(the("log_b"))
	tap(JOY_BUTTON_A, 0.7)
	check(m._there(the("log_b")), "the branch still lies there")
	check(texts().has(m.c.say("use_chest")), "the screen says that the bag is full (%s)" % [texts()])
	return true


func test_heads_go_up_in_a_talk() -> bool:
	# The camera looks down. A person who talks lifts the head by a few degrees, the actions of the file stay as they are
	for id in ["bronkings", "leina"]:
		var a = m.world.people[id]
		beside(id)
		run(0.5)
		same(a.rig.nod, [], "%s: the head rests" % id)
		m._talk(id)
		run(1.2)
		check(a.rig.nod.size() == 1 and a.rig.nod[0][0] == a.bone("head") and a.rig.nod[0][0] >= 0, "%s: the bone of the head turns" % id)
		var up: float = rad_to_deg(asin((a.rig.nod[0][1] * Vector3(0, 0, 1)).y)) if a.rig.nod.size() else 0.0
		check(up > 4.5 and up < 7.5, "%s: the face goes up by some degrees (%.1f)" % [id, up])
		m._close_talk()
		run(1.5)
		same(a.rig.nod, [], "%s: and down again" % id)
	return true


func test_flowers_leave_the_smile_free() -> bool:
	# Leina holds the flowers of the painting. In a talk the hand sinks, wherever Simm stands and Leina turns to
	var a = m.world.people.leina
	var flowers = a.rig.holds.filter(func(h): return h.bone == a.bone("hand_r"))[0].node
	var tried := 0
	for i in 8:
		var q: Vector2 = m.world.yard.things.leina.at + Vector2.RIGHT.rotated(i * TAU / 8) * 0.62
		if not m.world.yard.free_at(q): continue
		m.pos = q
		m._talk("leina")
		run(1.5)
		await draw()
		if a.ahead().y < -0.3:                  # Leina's back is turned to the camera
			m._close_talk()
			continue
		tried += 1
		var r := Rect2()
		for n in flowers.find_children("*", "MeshInstance3D", true, false):
			for k in 8:
				var p: Vector2 = m.world.screen(n.to_global(n.get_aabb().get_endpoint(k)))
				r = r.expand(p) if r.has_area() or r.position != Vector2.ZERO else Rect2(p, Vector2.ZERO)
		var mouth: Vector2 = m.world.screen(a.to_global(Vector3(0, 1.13, 0.12)))
		check(r.has_area() and not r.grow(4).has_point(mouth), "Simm at %d: the flowers %s leave the mouth %s free" % [i, r, mouth])
		m._close_talk()
		run(1.0)
	check(tried >= 3, "places tried (%d)" % tried)
	return true


func test_preview_starts_on_free_ground() -> bool:
	# straight after making things at the bench: Simm turns away from it and the preview is green
	m.c.add("wood", 5)
	m.c.add("stone", 4)
	beside("bench")
	run(0.2)
	m._begin_build("fire", false)
	run(0.1)
	same([m.mode, m.building.ok], ["build", true], "the fire starts on free ground")
	tap(JOY_BUTTON_A)
	same([m.mode, m.c.s.placed.size()], ["play", 1], "one press puts it there")
	return true


func test_a_row_waits_for_simm() -> bool:
	# Walls, windows and floors: the preview stays after each piece, on the piece that was just built. The next place is free
	# when Simm has walked on, and a press before that costs nothing.
	m.c.add("wood", 8)
	m.pos = Vector2(0.4, -0.3)
	m.world.people.simm.want = 0.0
	m._begin_build("wall", false)
	run(0.1)
	same([m.mode, m.building.ok], ["build", true], "the first piece starts on free ground")
	tap(JOY_BUTTON_A)
	same([m.mode, m.c.s.placed.size(), m.building.ok], ["build", 1, false], "built, and the preview waits")
	tap(JOY_BUTTON_A)
	same([m.c.s.placed.size(), m.c.have("wood"), m.hud.v.rows[-1].text], [1, 6, m.c.say("no_room")], "a second press says that there is no room")
	lean(Vector2.RIGHT)
	until(func(): return m.building.ok, 3.0)
	lean(Vector2.ZERO)
	same(m.building.ok, true, "some steps on there is room again")
	tap(JOY_BUTTON_A)
	same([m.c.s.placed.size(), m.c.have("wood")], [2, 4], "the second wall")
	tap(JOY_BUTTON_B)
	same(m.mode, "play", "B ends the row")
	return true


func test_put_back_where_somebody_stands() -> bool:
	# Lifted, a walk onto its old place, B: nobody ends inside the thing, and the next step is a step and not a jump
	var at := Vector2(0.25, -0.5)
	for id in ["chest", "bed", "garden", "fire"]:
		for d in 8:
			fresh()
			var it := built(id, at)
			beside(it)
			tap(JOY_BUTTON_X)
			same([m.mode, m.building.get("lifted", false)], ["build", true], "%s: lifted" % id)
			walk_to(at)
			check(m.pos.distance_to(at) < 0.06, "%s: Simm stands on its place" % id)
			if d % 2:
				m.c.s.nups = {"come": true, "friend": true, "pets": 0, "day": 1}
				m.world.nups.visible = true
				m.world.nups.at = at + Vector2(0.10, 0.05)
			tap(JOY_BUTTON_B, 0.0)
			same([m.mode, m.c.s.placed[0].at], ["play", at], "%s: back on its place" % id)
			check(m.world.yard.free_at(m.pos), "%s: Simm is beside it (%s)" % [id, m.pos])
			if d % 2: check(not m.world.yard._in_something(m.world.nups.at, 0.13), "%s: Nups is beside it (%s)" % [id, m.world.nups.at])
			var from: Vector2 = m.pos
			lean(Vector2.RIGHT.rotated(d * TAU / 8))
			m.step(1.0 / 30)
			lean(Vector2.ZERO)
			check(m.pos.distance_to(from) < 0.08, "%s: the next step is %.2f m long" % [id, m.pos.distance_to(from)])
	return true


func test_movements_end_with_their_thing() -> bool:
	# A thing that was just put down, shaken or picked still moves for a moment. When it is lifted, or set back for a new day or
	# a new adventure, that movement ends with it. The runner counts every logged error.
	for steps in [1, 3, 6]:
		fresh()
		beside(built("chest", Vector2(0.25, -0.5)))
		tap(JOY_BUTTON_X, 0.1)
		tap(JOY_BUTTON_A, 0.0)
		same([m.mode, m.c.s.placed.size()], ["play", 1], "put down")
		for i in steps: m.step(1.0 / 30)
		tap(JOY_BUTTON_X, 0.5)
		same([m.mode, m.c.s.placed.size()], ["build", 0], "and lifted again %d steps later" % steps)
		tap(JOY_BUTTON_B)
	fresh()
	beside(built("chest", Vector2(0.25, -0.5)))
	run(0.5)
	tap(JOY_BUTTON_A, 0.0)
	same(m.win.ui.page, "chest", "opened")
	tap(JOY_BUTTON_B, 0.05)
	tap(JOY_BUTTON_X, 0.5)
	same(m.mode, "build", "closed and lifted at once")
	tap(JOY_BUTTON_B)
	# whole again, in the place of the layout, and there for the next press
	var stands := func(id: String, when: String) -> void:
		var n: Node3D = m.world.nodes[id]
		same([n.visible, n.transform.is_equal_approx(m.world.home[id]), m._there(id)], [true, true, true], "%s: %s" % [id, when])
	var stone := the("stone_b")
	var oak := the("oak_smith")
	for wait in [0.03, 0.10, 0.17]:
		fresh()
		beside(stone)
		tap(JOY_BUTTON_A, 0.0)
		until(func(): return m.c.have("stone") > 0, 1.0)
		run(wait)
		m._again()
		run(1.0)
		stands.call(stone, "a new adventure %.2f s after it was picked" % wait)
	for wait in [0.3, 0.8, 1.1]:
		fresh()
		m.c.take(oak, "tree")
		m.world.used(oak, m.pos)
		run(wait)
		m._again()
		run(2.0)
		stands.call(oak, "a new adventure %.1f s after it began to fall" % wait)
	fresh()
	beside(stone)
	m.c.s.time = m.c.data.day_length - 0.30
	tap(JOY_BUTTON_A, 0.0)
	until(func(): return m.c.have("stone") > 0, 1.0)
	same(m.c.s.day, 1, "picked in the last moment of the day")
	run(1.0)
	same(m.c.s.day, 2, "the next day")
	stands.call(stone, "back at dawn")
	return true


func test_rubble_leaves_the_boots_free() -> bool:
	# Bronkings turns to Simm on the spot. No stone that is left of the boulder may stick in a boot then, whatever the turn.
	m.world.used("boulder", m.pos)
	var who = m.world.people.bronkings
	var legs: Dictionary = await _legs(who)
	same(legs.ankles.map(func(p): return _inside(legs, p)), [true, true], "both ankles are inside the boots, so the count works")
	var stones: Array = m.world.other["boulder"].get_children()
	same(stones.size(), 4, "stones")
	var least := INF
	for i in stones.size():
		var points := {}
		for n in stones[i].find_children("*", "MeshInstance3D", true, false):
			for p in n.mesh.get_faces(): points[n.global_transform * p] = true
		for p in points: least = minf(least, Vector2(p.x - who.position.x, p.z - who.position.z).length())
		for turn in range(0, 360, 5):
			who.want = deg_to_rad(turn)
			who.yaw = who.want
			who.step(0.0)
			var into: Transform3D = who.global_transform.affine_inverse()
			var n := 0
			for p in points: n += 1 if _inside(legs, into * p) else 0
			if n: check(false, "stone %d: %d points are in the boots when Bronkings looks to %d degrees" % [i, n, turn])
	print("  the rubble begins %.2f m from the middle of Bronkings" % least)
	return true


const CELL := 0.02

func _legs(who: Node3D) -> Dictionary:
	# The legs of a person as they are drawn: triangles in the person's own space, sorted into squares of 2 cm on the ground.
	# The painted stance is added in the last moment before the picture and taken back after it, so the bones are read in between.
	var sk: Skeleton3D = who.rig.get_skeleton()
	var pose := []
	var read := func() -> void:
		pose.clear()
		for i in sk.get_bone_count(): pose.append(sk.get_bone_global_pose(i))
	sk.skeleton_updated.connect(read)
	m.step(1.0 / 30)
	await draw()
	sk.skeleton_updated.disconnect(read)
	var into: Transform3D = who.global_transform.affine_inverse() * sk.global_transform
	var out := {"cells": {}, "ankles": []}
	for id in ["foot_l", "foot_r"]: out.ankles.append((into * pose[sk.find_bone(id)] as Transform3D).origin)
	for n in who.model.find_children("*", "MeshInstance3D", true, false):
		if n.skin == null: continue
		var bones := []
		for b in n.skin.get_bind_count():
			var i: int = n.skin.get_bind_bone(b)
			bones.append(into * pose[i if i >= 0 else sk.find_bone(n.skin.get_bind_name(b))] * n.skin.get_bind_pose(b))
		for s in n.mesh.get_surface_count():
			var a: Array = n.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			var list: PackedInt32Array = a[Mesh.ARRAY_INDEX]
			var which: PackedInt32Array = a[Mesh.ARRAY_BONES]
			var much: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
			var per := which.size() / v.size()
			for i in range(0, list.size(), 3):
				if v[list[i]].y > 0.6: continue
				var t := []
				for k in 3:
					var j := list[i + k]
					var q := Vector3.ZERO
					for e in range(j * per, j * per + per): if much[e] > 0.0: q += much[e] * (bones[which[e]] * v[j])
					t.append(q)
				var low := Vector2i(floori(minf(t[0].x, minf(t[1].x, t[2].x)) / CELL), floori(minf(t[0].z, minf(t[1].z, t[2].z)) / CELL))
				var top := Vector2i(floori(maxf(t[0].x, maxf(t[1].x, t[2].x)) / CELL), floori(maxf(t[0].z, maxf(t[1].z, t[2].z)) / CELL))
				for x in range(low.x, top.x + 1):
					for z in range(low.y, top.y + 1):
						if not out.cells.has(Vector2i(x, z)): out.cells[Vector2i(x, z)] = []
						out.cells[Vector2i(x, z)].append(t)
	return out


func _inside(legs: Dictionary, p: Vector3) -> bool:
	# a line straight down from a point inside a closed body leaves it once more often than it enters it
	var n := 0
	for t in legs.cells.get(Vector2i(floori(p.x / CELL), floori(p.z / CELL)), []):
		var d: float = (t[1].z - t[2].z) * (t[0].x - t[2].x) + (t[2].x - t[1].x) * (t[0].z - t[2].z)
		if absf(d) < 1e-12: continue
		var u: float = ((t[1].z - t[2].z) * (p.x - t[2].x) + (t[2].x - t[1].x) * (p.z - t[2].z)) / d
		var w: float = ((t[2].z - t[0].z) * (p.x - t[2].x) + (t[0].x - t[2].x) * (p.z - t[2].z)) / d
		if u >= 0.0 and w >= 0.0 and u + w <= 1.0 and u * t[0].y + w * t[1].y + (1.0 - u - w) * t[2].y < p.y: n += 1 if d > 0.0 else -1
	return n != 0


func test_build_lift_and_take_apart() -> bool:
	m.c.add("wood", 5)
	m.c.add("stone", 4)
	m.pos = Vector2(0.4, -0.3)
	m.world.people.simm.want = 0.0
	m._begin_build("fire", false)
	run(0.1)
	same([m.mode, m.building.ok], ["build", true], "a free place in front of Simm")
	same(m.world._tool, null, "both hands are free while building")
	tap(JOY_BUTTON_A)
	same([m.mode, m.c.s.placed.size(), m.c.have("wood"), m.c.have("stone")], ["play", 1, 0, 0], "the fire stands and is paid")
	var id: String = m.c.s.placed[0].key
	var at: Vector2 = m.c.s.placed[0].at
	beside(id)
	same([m.target, m.hud.v.prompt.get("also", {}).get("key", "")], [id, "x"], "the sign offers to lift it")
	tap(JOY_BUTTON_X)
	same([m.mode, m.c.s.placed.size()], ["build", 0], "lifted")
	tap(JOY_BUTTON_X)
	same(m.building.turn, 1, "X turns it")
	tap(JOY_BUTTON_B)
	same([m.mode, m.c.s.placed.size(), m.c.s.placed[0].at, m.c.s.placed[0].turn], ["play", 1, at, 0], "B puts it back where it stood")
	id = m.c.s.placed[0].key
	beside(id)
	tap(JOY_BUTTON_X)
	tap(JOY_BUTTON_Y)
	same([m.mode, m.c.s.placed.size(), m.c.have("wood"), m.c.have("stone")], ["play", 0, 5, 4], "taken apart: everything comes back")
	same(m.world.nodes.has(id), false, "nothing is left on the ground")
	same(m.world.lights.size(), 0, "and no light")
	return true


func built(id: String, at: Vector2) -> String:
	# this thing stands in the clearing, paid for, at a place the game allows
	for k in m.c.by_id[id].cost: m.c.add(k, m.c.cost(id)[k])
	check(m.world.yard.fits(id, at, 0, m._there), "%s fits at %s" % [id, at])
	check(m.c.place(id, at, 0).ok, "%s is paid for" % id)
	m._n += 1
	var p: Dictionary = m.c.s.placed[-1]
	p["key"] = "built_%d" % m._n
	m.world.add_piece(p.key, id, at, 0)
	return p.key


func test_chest_bed_and_furnace() -> bool:
	# Every thing with an obvious use answers to A; X still lifts it
	var chest := built("chest", Vector2(0.25, -0.5))
	m.c.add("wood", 24)
	m.c.add("stone", 5)
	beside(chest)
	same([m.target, m.hud.v.prompt.text, m.hud.v.prompt.also.key], [chest, m.c.say("open"), "x"], "the sign on the chest")
	tap(JOY_BUTTON_A)
	same([m.win.ui.page, m.win.ui.focus], ["chest", "mine:wood#0"], "A opens it")
	var time: float = m.c.s.time
	tap(JOY_BUTTON_A)
	tap(JOY_BUTTON_DPAD_RIGHT)
	tap(JOY_BUTTON_A)
	same([m.c.s.bag, m.c.s.placed[0].items], [{"wood": 4}, {"wood": 20, "stone": 5}], "two stacks went in")
	same(m.c.s.time, time, "the day waits while the chest is open")
	tap(JOY_BUTTON_X)
	same([m.c.s.bag, m.c.s.placed[0].items], [{}, {"wood": 24, "stone": 5}], "X puts in what the chest already has")
	tap(JOY_BUTTON_B)
	same([m.win.is_open(), m.mode], [false, "play"], "B closes it")
	tap(JOY_BUTTON_X)
	same([m.mode, m.c.s.carry.items], ["build", {"wood": 24, "stone": 5}], "X lifts it with everything inside")
	tap(JOY_BUTTON_B)
	same(m.c.s.placed[0].items, {"wood": 24, "stone": 5}, "and B puts it back")
	# the bench uses what lies in the chest
	m.c.add("fiber", 1)
	beside("bench")
	tap(JOY_BUTTON_A)
	tap(JOY_BUTTON_A)
	same([m.c.s.tools.has("pickaxe"), m.c.s.placed[0].items], [true, {"wood": 21, "stone": 2}], "a pickaxe from the things in the chest")
	tap(JOY_BUTTON_B)
	# taken apart with things inside
	chest = m.c.s.placed[0].key
	beside(chest)
	tap(JOY_BUTTON_X)
	tap(JOY_BUTTON_Y)
	same([m.mode, m.c.s.placed.size(), m.c.s.bag], ["play", 0, {"wood": 27, "stone": 2, "fiber": 2}], "taken apart: material and contents are in the bag")
	# a furnace opens the recipes it is for
	var oven := built("furnace", Vector2(0.25, -0.5))
	beside(oven)
	same([m.target, m.hud.v.prompt.text], [oven, m.c.say("smelt")], "the sign on the furnace")
	tap(JOY_BUTTON_A)
	same([m.win.ui.page, m.win.ui.focus], ["bag", "recipe:slab"], "stone slabs come first, since there is stone")
	tap(JOY_BUTTON_A)
	same([m.c.have("slab"), m.c.have("stone")], [1, 0], "smelted")
	tap(JOY_BUTTON_B)
	# a bed is as good as the tent
	var bed := built("bed", Vector2(0.25, 0.75))
	beside(bed)
	same([m.target, m.hud.v.prompt.text], [bed, m.c.say("rest")], "the sign on the bed")
	var day: int = m.c.s.day
	tap(JOY_BUTTON_A)
	check(until(func(): return m.win.ui.page == "card"), "a morning comes")
	same([m.c.s.day, m.c.s.done.has("rest")], [day + 1, true], "the next day, and the goal is met")
	return true


func test_tapping_a_all_the_time() -> bool:
	# a child who never stops tapping A still sees the morning card once, for a moment, and does not sleep through the next day
	beside("tent")
	var seen := 0.0
	var cards := 0
	var open := false
	for i in 30 * 8:
		if i % 5 == 0:
			pad(JOY_BUTTON_A)
			pad(JOY_BUTTON_A, false)
		m.step(1.0 / 30)
		var now: bool = m.win.ui.page == "card"
		if now and not open: cards += 1
		if now: seen += 1.0 / 30
		open = now
	same([cards, m.c.s.day], [1, 2], "one night, one card")
	check(seen >= 0.6 and seen < 1.0, "the card stays for %.2f s" % seen)
	# what a friend says stays too, and the next tap goes on
	beside("leina")
	tap(JOY_BUTTON_A, 0.05)
	var step: String = m.talk.get("step", "")
	tap(JOY_BUTTON_A, 0.05)
	same(m.talk.get("step", ""), step, "a second tap at once leaves the words there")
	run(0.3)
	tap(JOY_BUTTON_A, 0.05)
	check(m.talk.get("step", "") != step, "a tap after that goes on")
	return true


func test_cards_wait_for_their_turn() -> bool:
	# The card about a new friend, and the one of the morning, are shown when no other page is open. None is lost, none comes twice.
	for b in [JOY_BUTTON_START, JOY_BUTTON_BACK, JOY_BUTTON_B]:
		fresh()
		thanks_of_leina()
		tap(b)
		if b != JOY_BUTTON_B:
			same(m.win.ui.page, {JOY_BUTTON_START: "pause", JOY_BUTTON_BACK: "bag"}[b], "the page that was asked for opens first")
			run(2.0)
			tap(JOY_BUTTON_B)
		same([m.win.ui.page, m.win.ui.card.get("title", "")], ["card", m.c.say("c_leina")], "then the card about the new friend")
		run(0.7)
		tap(JOY_BUTTON_A)
		run(1.0)
		same([m.win.is_open(), m.cards.size()], [false, 0], "once")
	# the window of the game goes behind another one while the night turns to morning
	fresh()
	beside("tent")
	tap(JOY_BUTTON_A)
	until(func(): return m.c.s.day == 2)
	lose_focus()
	same([m.win.ui.page, m.fade.p > 0.0], ["pause", true], "the pause page comes before the morning is there")
	run(2.0)
	same([m.win.ui.page, m.fade.p], ["pause", 0.0], "and stays")
	tap(JOY_BUTTON_B)
	same([m.win.ui.page, m.win.ui.card.get("title", "")], ["card", m.c.say("c_morning")], "the morning card comes after it")
	run(0.7)
	tap(JOY_BUTTON_A)
	# two at once come one after the other
	for title in ["one", "two"]: m._card({"pic": "wood", "title": title})
	var seen := []
	for i in 2:
		run(0.7)
		seen.append(m.win.ui.card.title if m.win.ui.page == "card" else "")
		tap(JOY_BUTTON_A)
	same([seen, m.win.is_open()], [["one", "two"], false], "two cards")
	return true


func thanks_of_leina() -> void:
	# up to the moment in which Leina says thanks for the carrots
	m.c.add("carrot", 3)
	beside("leina")
	tap(JOY_BUTTON_A, 0.4)
	if m.talk.get("step", "") == "line": tap(JOY_BUTTON_A, 0.4)
	tap(JOY_BUTTON_A, 0.4)
	same([m.talk.get("step", ""), m.talk.get("friend", false)], ["thanks", true], "Leina says thanks")


func test_windows_stop_the_clearing() -> bool:
	run(1.0)
	var time: float = m.c.s.time
	m._open_bag("")
	run(3.0)
	same(m.c.s.time, time, "the day waits while a window is open")
	tap(JOY_BUTTON_B)
	run(1.0)
	check(m.c.s.time > time, "and goes on afterwards")
	return true


func test_night() -> bool:
	var energy: float = m.world.sun.light_energy
	m.c.s.time = m.c.data.night_from - 0.5
	run(1.0)
	check(m.hud.v.banner != null or m.banners.size() > 0, "the evening is announced")
	same(m.hud.v.sky != "day", true, "the sky sign changes")
	m.c.s.time = m.c.data.night_from + 20.0
	run(0.2)
	check(m.world.sun.light_energy < energy * 0.5 and m.world.night > 0.9, "the light is low and blue")
	check(m.world._flies.any(func(f): return f[0].visible), "fireflies")
	var hearts: float = m.c.s.health
	m.banners.clear()
	m.c.s.time = m.c.data.day_length - 0.5
	m.c.s.xp = 20
	run(1.5)
	same([m.c.s.day, m.c.s.health], [2, hearts], "who stays up sees the next morning, nobody is hurt")
	same([m.c.s.level, m.c.s.xp, m.banners.map(func(b): return b.title)], [2, 5, [m.c.say("c_level"), m.c.say("day", "2")]], "and gets 20 points: a new level is announced, then the day")
	beside("tent")
	tap(JOY_BUTTON_A, 1.5)
	same([m.c.s.day, m.win.ui.page], [3, "card"], "sleeping leads to the morning card")
	return true


func _nightfall(more := 6.0) -> void:
	m.c.s.time = m.c.data.night_from + 10.0
	run(more)


func test_moss_touch() -> bool:
	_nightfall()
	same(m.world._moss.map(func(q): return q.visible), [true, true, true, true], "four creatures in the clearing")
	check(range(4).all(func(i): return m.world._moss[i].at == m.night.list[i].at), "drawn where the rules have them")
	var tops := {}
	for q in m.world._moss: tops[q.head.name] = true
	same(tops.size(), 4, "each has something else on its head")
	var hearts: float = m.c.s.health
	m.night.list[0].at = m.pos + Vector2(0.2, 0.1)
	run(0.1)
	same([m.c.s.health, m.hud.v.ouch > 0.5, m.world.people.simm.fright > 0.3], [hearts - 1.0, true, true], "a touch: one heart, and Simm jumps")
	same(m.mode, "play", "the game goes on at once")
	for e in m.night.list: e.at = m.pos + Vector2(0.1, 0.1) * (e.n + 1)
	run(1.0)
	same(m.c.s.health, hearts - 1.0, "for two seconds nobody can touch Simm again")
	m.win.show_page("bag")
	var at: Array = m.night.list.map(func(e): return [e.at, e.t])
	run(5.0)
	same(m.night.list.map(func(e): return [e.at, e.t]), at, "while a page is open nothing moves")
	m.win.close()
	return true


func test_moss_hits_and_tuft() -> bool:
	_nightfall()
	var e: Dictionary = m.night.list[2]
	m.night.list = [e]
	var xp: int = m.c.s.xp
	for i in 2:
		e.at = m.world.yard.push(m.pos + Vector2(0.0, 0.85))
		tap(JOY_BUTTON_X, 0.1)
		same(m.busy.get("kind", ""), "swing", "X swings, whatever else is near")
		same(e.hits, i, "nothing happens before the tool comes down")
		run(0.3)
		same(e.hits, i + 1, "then it is hit")
		run(0.4)
	same([m.c.s.tufts.size(), m.c.s.xp - xp], [1, 8], "a tuft of moss stays, and 8 points")
	run(1.5)
	same([m.night.list.size(), m.world._tufts[0].visible, m.world._moss[2].visible], [0, true, false], "the creature is gone for this night")
	m.pos = m.c.s.tufts[0].at
	run(0.1)
	same([m.c.in_bag("cloth"), m.c.in_bag("bone"), m.c.s.tufts.size(), m.world._tufts[0].visible], [2, 1, 0, false], "Simm walks over it: all of it is in the bag")
	same(m.c.s.health, 5.0, "nobody was hurt")
	return true


func test_moss_and_light() -> bool:
	m.c.s.tools.append("torch")
	for i in m.c.data.tools.size():
		if m.c.data.tools[i].id == "torch": m.c.s.tool = i
	run(0.1)
	same(m._lamps().map(func(l): return l.r), [m.Night.TORCH], "the torch in the hand is a light that protects")
	_nightfall(30.0)
	same([m.c.s.health, m.night.list.all(func(e): return e.at.distance_to(m.pos) > m.Night.TORCH - 0.05)], [5.0, true], "with the torch nobody comes near")
	m.c.s.tool = 0
	m.c.s.placed.append({"id": "fire", "at": Vector2(-0.25, -0.75), "turn": 0, "day": 1, "paid": {}, "key": "built_77"})
	m.world.add_piece("built_77", "fire", Vector2(-0.25, -0.75), 0)
	run(0.1)
	same(m._lamps(), [{"at": Vector2(-0.25, -0.75), "r": m.Night.FIRE}], "a fire protects where it stands")
	run(40.0)
	same(m.c.s.health, 5.0, "beside a fire nobody comes near")
	return true


func test_moss_no_hearts_left() -> bool:
	m.c.add("wood", 7)
	m.c.s.health = 1.0
	m.c.s.food = 90.0
	_nightfall()
	m.night.list[0].at = m.pos + Vector2(0.2, 0.1)
	run(0.1)
	same([m.mode, m.c.s.health], ["sleep", 0.0], "without hearts the night is over")
	run(2.0)
	same([m.c.s.day, m.c.s.health, roundi(m.c.s.food), m.c.in_bag("wood")], [2, 5.0, 90, 7], "the next morning: healthy, and nothing is lost")
	same([m.win.ui.page, m.win.ui.card.title, m.win.ui.card.sub], ["card", m.c.say("c_morning"), m.c.say("all_there")], "the card says so")
	check(m.world.yard.gap("tent", m.pos) < 1.2 and m.world.yard.free_at(m.pos, 0.15), "Simm stands at the tent")
	same([m.night.list.size(), m.world._moss.any(func(q): return q.visible)], [0, false], "the creatures are gone")
	tap(JOY_BUTTON_A, 0.3)
	same([m.win.is_open(), m.mode], [false, "play"], "and the day begins")
	m._sleep()
	run(2.0)
	same(m.win.ui.card.sub, m.c.say("day", "3"), "an ordinary morning says which day it is")
	return true


func test_calm_night_switch() -> bool:
	m.win.show_page("settings")
	for i in 4: tap(JOY_BUTTON_DPAD_DOWN, 0.1)
	check(m.win.ui.focus.begins_with("calm:"), "four steps down lead to the calm night: %s" % m.win.ui.focus)
	tap(JOY_BUTTON_DPAD_LEFT, 0.1)
	same(m.win.ui.focus, "calm:1", "left stays in this row")
	tap(JOY_BUTTON_A, 0.1)
	same([m.win.ui.focus, m.c.options.calm], ["calm:1", true], "and A switches it on")
	m.win.close()
	m.c.s.nups.come = true               # no falling star in between
	m.banners.clear()
	m.hud.v.banner = null
	m.last_sky = "night"
	_nightfall(0.5)
	same([m.hud.v.banner.title, m.hud.v.banner.sub], [m.c.say("night"), m.c.say("calm")], "the sign says that the night is calm")
	run(30.0)
	same([m.night.list.size(), m.c.s.health], [0, 5.0], "nobody comes")
	m.c.options.calm = false
	return true


func test_light_goes_on_while_building() -> bool:
	m.c.add("wood", 5)
	m.c.add("stone", 4)
	m.c.s.time = m.c.data.night_from + 20.0
	run(0.2)
	m._begin_build("fire", false)
	run(0.2)
	same([m.mode, m.world.night > 0.9], ["build", true], "building at night, by night light")
	m.c.s.time = 10.0
	run(0.2)
	same([m.mode, m.world.night], ["build", 0.0], "building by day, by daylight")
	return true


func test_grass_lies_low_in_a_ring() -> bool:
	# a blade that pokes through a ring of light is a dark speck in it. So both kinds of grass know every ring that can be seen
	var seen := func() -> Array:
		return (m.world._rings + [m.world._spot]).filter(func(r): return r.visible).map(func(r): return Vector3(r.position.x, r.position.z, r.scale.x))
	var known := func(k: int) -> Array:
		var mat: ShaderMaterial = m.world.grass_mats[k]
		var n = mat.get_shader_parameter("lit_count")
		return Array(mat.get_shader_parameter("lit")).slice(0, n) if n else []
	same(m.world.grass_mats.size(), 2, "low and tall grass")
	run(0.2)
	check(seen.call().size() >= 3, "rings under what the first goal needs")
	for k in 2: same(known.call(k), seen.call(), "the grass knows these rings")
	m.c.add("wood", 5)
	m.c.add("stone", 4)
	m._begin_build("fire", false)
	run(0.2)
	same(seen.call().size(), 1, "one ring under a thing that is being placed")
	for k in 2: same(known.call(k), seen.call(), "the grass knows this ring")
	m._leave_build()
	m._open_bag("")
	run(0.2)
	for k in 2: same(known.call(k), [], "no ring while a window is open, so the grass stands up")
	m.win.close()
	return true


func test_free_hands() -> bool:
	m.c.s.tool = 1
	run(0.1)
	var axe: Node = m.world._tool
	same([m.world.held, axe != null], ["axe", true], "the chosen tool is in the hand")
	run(0.5)
	same(m.world._tool, axe, "and stays the same thing while nothing changes")
	beside("leina")
	m._talk("leina")
	run(0.1)
	same([m.talk.is_empty(), m.world._tool], [false, null], "no axe in the hand during a talk")
	m._close_talk()
	run(0.1)
	same(m.world.held, "axe", "the axe is back")
	m.c.add("wood", 5)
	m.c.add("stone", 4)
	m._begin_build("fire", false)
	run(0.1)
	same(m.world._tool, null, "both hands for building")
	tap(JOY_BUTTON_B)
	same([m.mode, m.world.held], ["play", "axe"], "and the axe again")
	m.c.s.nups = {"come": true, "friend": true, "pets": 0, "day": 1}
	m.world.nups.visible = true
	m.world.nups.at = m.pos + Vector2(0.5, 0)
	m.world.nups.joy = 1.0
	run(0.1)
	same(m.world._tool, null, "no axe over the head of Nups")
	return true


func test_signs_leave_faces_free() -> bool:
	var worst := 0.0
	var where := ""
	var worst_simm := 0.0
	var where_simm := ""
	var n := 0
	for s in SHAPES:
		root.size = s
		await draw()
		for id in ["leina", "bronkings"]:
			for i in 8:
				var q: Vector2 = m.world.yard.things[id].at + Vector2.RIGHT.rotated(i * TAU / 8) * 0.62
				if not m.world.yard.free_at(q): continue
				m.pos = q
				m.world.people.simm.face(m.world.yard.things[id].at - q)
				for talk in [false, true]:
					m._close_talk()
					if talk: m._talk(id)
					run(0.2)
					m.hud._seat = {}                 # the place where the sign comes to rest, not its way there
					await draw()
					var r: Rect2 = m.hud.rects.get("bubble" if talk else "prompt", Rect2())
					if not r.has_area():
						if talk: check(false, "%s has a bubble at %s" % [id, s])
						continue
					n += 1
					check(Rect2(Vector2.ZERO, Vector2(s)).encloses(r), "%s: the sign is inside the window %s: %s" % [id, s, r])
					var part: float = m.hud._covers(r, m.hud.v.heads[id])
					if part > worst:
						worst = part
						where = "%s at %s, talk %s, Simm %d" % [id, s, talk, i]
					part = m.hud._covers(r, m.hud.v.heads.simm)
					if part > worst_simm:
						worst_simm = part
						where_simm = "%s at %s, talk %s, Simm %d" % [id, s, talk, i]
	m._close_talk()
	root.size = Vector2i(1920, 1080)
	await draw()
	check(n > 40, "signs looked at (%d)" % n)
	check(worst < 0.02, "a sign leaves the face it belongs to free (%.0f percent covered, %s)" % [worst * 100.0, where])
	check(worst_simm < 0.2, "a sign covers less than a fifth of Simm's face (%.0f percent, %s)" % [worst_simm * 100.0, where_simm])
	print("  a sign covers at most %.0f percent of the face it belongs to and %.0f percent of Simm's (%s)" % [worst * 100.0, worst_simm * 100.0, where_simm])
	return true


func test_signs_can_be_read() -> bool:
	# What stands on the play screen itself: no letters under 26 px at 1080p, the letters on buttons included, few words,
	# and enough contrast even where the sunlit ground shines through a panel. The words are counted like fixtures/ux_route.cjs does.
	var rule := RegEx.create_from_string("[\\p{L}\\p{N}][\\p{L}\\p{N}%/.:-]*")
	var least := {"size": 999.0, "text": ""}
	var most := {}
	var pad_et := {}                                  # the same device and language as the browser route
	root.size = Vector2i(1920, 1080)
	for l in ["et", "en"]:
		for pads in [true, false]:
			for what in ["start", "thing", "person", "two things", "talk", "build", "hungry", "news", "taken"]:
				fresh()
				m.c.lang = l
				fresh_signs()
				m.pad = pads
				match what:
					"start": m.walked = 0.0
					"thing": beside("bench")
					"person": beside("bronkings")
					"two things": beside(built("fire", Vector2(0.25, -0.5)))
					"talk":
						m.pos = Vector2(2.35, -0.05)
						m._talk("bronkings")
					"build":
						for id in ["wood", "stone"]: m.c.add(id, 5)
						m._begin_build("fire", false)
					"hungry": m.c.s.food = 30.0
					"news": m._banner({"pic": "pickaxe", "title": m.c.say("c_pickaxe"), "sub": m.c.say("c_pickaxe2")})
					"taken":
						m._row("wood", "", true, false, 1)
						m._row("stone", "", false, false, 1)
				run(0.6)
				m.pad = pads
				await process_frame
				Kit.heard = []
				Kit.listen = true
				m.hud.queue_redraw()
				m.hud.corner.queue_redraw()
				await process_frame
				await process_frame
				Kit.listen = false
				var n := 0
				var frames := 0
				for e in Kit.heard:
					n += rule.search_all(e[0]).size()
					if e[0] == str(m.hud.v.level) and e[1] > 48.0: frames += 1      # the level is written once in every frame
					if e[1] < least.size:
						least.size = e[1]
						least.text = "%s, %s, %s %s" % [e[0], what, "pad" if pads else "keys", l]
				if not check_frames(n, frames, what): continue
				n /= frames
				most[what] = maxi(n, most.get(what, 0))
				if pads and l == "et": pad_et[what] = n
	check(least.size >= 26.0, "the smallest letters are %.1f px (%s)" % [least.size, least.text])
	for what in most: check(most[what] <= 25, "%s: %d words" % [what, most[what]])
	var ground := Color("f5cf90")
	var low := 99.0
	for e in [[Kit.INK, Kit.TEXT], [Kit.INK, Kit.GOOD], [Kit.INK_DEEP, Kit.TEXT], [Kit.INK_DEEP, Kit.TEXT_DIM], [Kit.INK_DEEP, Kit.NEED]]:
		low = minf(low, Kit.contrast(ground.blend(e[0]), e[1]))
	check(low >= 4.5, "the lowest contrast on a panel over sunlit ground is %.1f" % low)
	print("  signs: smallest letters %.1f px at 1080p (%s), lowest contrast %.1f" % [least.size, least.text, low])
	print("  words on the play screen, controller, Estonian: %s; the most in any language and device: %s" % [pad_et, most])
	fresh()
	return true


func check_frames(n: int, frames: int, what: String) -> bool:
	check(frames > 0 and n % maxi(frames, 1) == 0, "whole frames were written (%s: %d words in %d frames)" % [what, n, frames])
	return frames > 0


func test_signs_in_three_sizes() -> bool:
	# The size in the settings makes the signs larger. At every size and in every window they stay inside and apart.
	var bad := {}
	var n := 0
	for l in ["et", "en"]:
		m.c.lang = l
		for s in SHAPES:
			root.size = s
			for step in 3:
				m.c.options.size = step
				m.win.did.emit("option", "size")
				for pads in [true, false]:
					for what in ["walk", "talk", "build", "hungry", "news"]:
						fresh_signs()
						m.pad = pads
						match what:
							"talk":
								m.pos = Vector2(2.35, -0.05)
								m._talk("bronkings")
							"build":
								for id in ["wood", "stone"]: m.c.add(id, 5)
								m._begin_build("fire", false)
							"hungry": m.c.s.food = 30.0
							"news": m._banner({"pic": "pickaxe", "title": m.c.say("c_pickaxe"), "sub": m.c.say("c_pickaxe2")})
						run(1.0)
						m.hud._seat = {}
						await draw()
						var r: Dictionary = m.hud.rects.duplicate()
						if what == "hungry": r["food"] = Rect2(Vector2(r.hearts.end.x + 20 * m.hud.u(), r.hearts.position.y), Vector2(327, 84) * m.hud.u())
						var here := "%s %s size %d pad %s %s" % [what, s, step, pads, l]
						var fixed: Array = ["level", "hearts", "food", "goal", "sky", "bar", "bag", "legend", "banner"].filter(func(id): return r.has(id))
						for id in fixed + ["prompt", "bubble"]:
							if not r.has(id): continue
							n += 1
							if not Rect2(Vector2.ZERO, Vector2(s)).grow(1.0).encloses(r[id]): bad["%s leaves the window" % id] = "%s %s" % [here, r[id]]
						for i in fixed.size():
							for j in range(i + 1, fixed.size()):
								if r[fixed[i]].grow(-1.0).intersects(r[fixed[j]].grow(-1.0)): bad["%s lies on %s" % [fixed[i], fixed[j]]] = here
	for b in bad: check(false, "%s (last on %s)" % [b, bad[b]])
	check(n > 1000, "signs looked at (%d)" % n)
	m.c.options.size = 0
	m.win.did.emit("option", "size")
	root.size = Vector2i(1920, 1080)
	fresh_signs()
	return true


func test_signs_can_be_hit_with_the_mouse() -> bool:
	# Everything on the play screen that a click is meant for is at least 78 px large at 1920 x 1080, also where the drawing is
	# smaller: the answers in a speech bubble, the sign at a thing, the line while building.
	var least := {}
	var drawn := {}
	for what in ["walk", "thing", "talk", "build", "lifted"]:
		fresh()
		match what:
			"thing": beside(built("fire", Vector2(0.25, -0.5)))
			"talk":
				m.c.add("carrot", 3)
				beside("leina")
				m._talk("leina")
				run(0.4)
				if m.talk.step == "line": m._talk_on()
			"build":
				for id in ["wood", "stone"]: m.c.add(id, 5)
				m._begin_build("fire", false)
			"lifted": m._lift(built("fire", Vector2(0.25, -0.5)))
		run(0.5)
		await draw()
		var signs: Array = m.hud.rects.keys().filter(func(id): return id.begins_with("act_") or id.begins_with("tool") or id in ["also", "prompt", "bag", "goal", "level"])
		for id in signs:
			var r: Rect2 = m.hud.touch(id)
			var here: String = "%s, %s" % [id.trim_suffix(id.right(1)) if id.begins_with("tool") else id, what]
			least[here] = minf(least.get(here, INF), minf(r.size.x, r.size.y))
			drawn[here] = minf(drawn.get(here, INF), minf(m.hud.rects[id].size.x, m.hud.rects[id].size.y))
			check(r.grow(0.01).encloses(m.hud.rects[id]), "%s: what is drawn can be pressed" % here)
			for other in signs:
				if other != id and not (id in ["also", "prompt"] and other in ["also", "prompt"]) and r.intersects(m.hud.touch(other)): check(false, "%s and %s share a place" % [here, other])
	for here in least: check(least[here] >= 78.0, "%s: %.1f px" % [here, least[here]])
	for here in ["act_a, talk", "act_b, talk", "act_a, build", "act_y, lifted", "also, thing", "prompt, thing", "bag, walk", "goal, walk", "level, walk", "tool, walk"]: check(least.has(here), here + " was measured")
	print("  smallest sign to click %.1f px at 1080p, the smallest drawing %.1f px" % [least.values().min(), drawn.values().min()])
	# clicks just outside the drawing count
	for answer in ["act_b", "act_a"]:
		fresh()
		m.c.add("carrot", 3)
		beside("leina")
		m._talk("leina")
		run(0.4)
		if m.talk.step == "line": m._talk_on()
		run(0.5)
		m.hud._seat = {}
		await draw()
		var r: Rect2 = m.hud.touch(answer)
		var spot := Vector2(r.get_center().x, r.position.y + 2)
		check(not (m.hud.rects[answer] as Rect2).has_point(spot), "the place is above the word")
		click(spot, MOUSE_BUTTON_LEFT, 0.1)
		if answer == "act_b": same([m.talk.is_empty(), m.c.have("carrot")], [true, 3], "a click there says: later")
		else: same([m.talk.get("step", ""), m.c.have("carrot")], ["thanks", 0], "and there: give")
	fresh()
	for id in ["pause", "settings", "chest", "bag"]:
		if id == "chest":
			var it := built("chest", Vector2(0.25, -0.5))
			m.win.open_chest(m._placed(it))
		else: m.win.show_page(id)
		var foot: Array = m.win.list.filter(func(e): return e.k == "click" and e.id == "key:b")
		same(foot.size(), 1, "%s has a way back at the lower edge" % id)
		click(m.win.offset() + Vector2(foot[0].r.get_center().x, 1166.0) * m.win.u())
		same(m.win.ui.page, "pause" if id == "settings" else "", "%s: a click above the word goes back" % id)
		if m.win.is_open(): m.win.close()
	return true


func fresh_signs() -> void:
	m._close_talk()
	if m.mode == "build": m._leave_build()
	m.c.s.food = 100.0
	m.banners.clear()
	m.pos = Vector2(0.3, -0.5)


func test_trees_open_for_simm() -> bool:
	var oak = m.world._veils.filter(func(v): return v.asset == "oak" and v.n.position.x < -3.6)[0]
	same(oak.a, 1.0, "closed while nobody is behind it")
	m.pos = Vector2(-3.0, -3.1)
	run(1.0)
	check(oak.a < 0.5, "the oak turns half open when Simm is behind it (%.2f)" % oak.a)
	var way: float = oak.n.position.distance_to(m.world.cam.position)
	check(oak.mats.all(func(q): return _far(q) > 1.5 * way), "wood and leaves are drawn half open")
	m.pos = Vector2(0.3, -0.5)
	run(1.0)
	same(oak.a, 1.0, "and closes again")
	check(oak.mats.all(func(q): return _far(q) < 0.1), "wood and leaves are drawn closed")
	return true


func _far(q: Material) -> float:
	return q.get_shader_parameter("fade_far") if q is ShaderMaterial else q.distance_fade_max_distance


func _leaf(n: Node3D) -> Material:
	for q in n.find_children("*", "MeshInstance3D", true, false):
		for i in q.mesh.get_surface_count():
			var own: Material = q.get_surface_override_material(i)
			if own and own.resource_name.ends_with("_leaves"): return own
	return null


func test_a_picked_bush_keeps_its_light() -> bool:
	# plants have the soft light of the painting. A picked bush is another model: it must not change its colour
	var id := the("berry_bush_b")
	m.world._swap(id, "berry_bush_b_bare", 1.0)
	var full := _leaf(m.world.nodes[id])
	var bare := _leaf(m.world.other[id])
	check(full is ShaderMaterial and bare is ShaderMaterial, "both have the soft light")
	for k in ["tone", "right", "up", "middle", "span"]: same(bare.get_shader_parameter(k), full.get_shader_parameter(k), "the same " + k)
	m.world.other[id].visible = false
	return true


func test_the_corner_turns_clear() -> bool:
	# level, hearts and goal stand over the wood at the upper left: nobody may be lost behind them
	m.pos = Vector2(-3.0, -3.1)
	run(0.1)
	for i in 90:
		await process_frame
		if m.hud.corner.modulate.a < 0.3: break
	check(m.hud.corner.modulate.a < 0.3, "the corner is clear when Simm is behind it (%.2f)" % m.hud.corner.modulate.a)
	m.pos = Vector2(0.3, 0.0)
	run(0.1)
	for i in 90:
		await process_frame
		if m.hud.corner.modulate.a >= 1.0: break
	same(m.hud.corner.modulate.a, 1.0, "and comes back")
	return true


func test_nups_is_never_in_the_way() -> bool:
	m.c.s.nups = {"come": true, "friend": false, "day": 1} if not m.c.s.nups is Dictionary else (m.c.s.nups as Dictionary).merged({"come": true}, true)
	m.world.nups.visible = true
	m.world.nups.at = Vector2(0.4, -0.6)
	m.pos = Vector2(0.4, 0.0)
	m.world.people.simm.want = PI
	run(0.1)
	same([m.target, m.hud.v.prompt.text], ["nups", m.c.say("greet")], "a new friend can be greeted")
	tap(JOY_BUTTON_A, 0.4)
	check(m.c.s.nups.friend and m.c.have("star") == 6, "Nups is a friend and gives 6 star metal")
	until(func(): return m.win.is_open())
	run(0.7)
	same(m.win.ui.page, "card", "the card about a new friend")
	tap(JOY_BUTTON_A, 0.4)
	same(m.win.is_open(), false, "A closes it")
	run(0.5)
	tap(JOY_BUTTON_A, 0.2)
	check(m.world.nups.joy > 0.0 or m.target != "nups", "Nups likes to be petted")
	# it follows, and work beside it is still chosen first
	for id in [the("log_c"), the("stone_b")]:
		beside(id)
		m.world.nups.at = m.world.yard.push(m.world.yard.things[id].at + Vector2(0.05, -0.05), 0.13)
		m.step(0.02)
		same(m.target, id, "Nups stands on it and it can still be taken")
	m.pos = Vector2(0.4, 0.5)
	m.world.nups.at = Vector2(0.4, 0.9)
	for v in [1.0, 0.0]:
		var e := InputEventJoypadMotion.new()
		e.axis = JOY_AXIS_LEFT_Y
		e.axis_value = v
		send(e)
		run(0.35)
	check(m.pos.y > 0.9, "Simm walks through the place where Nups stood (%s)" % m.pos)
	return true


func test_goal_panel_tells_the_truth() -> bool:
	# a wish that was not fulfilled must not get a tick when a new day begins
	for g in ["pickaxe", "fire", "rest", "torch", "garden", "leina", "slept"]: m.c.s.done[g] = true
	m.c.s.tools.append_array(["pickaxe", "torch"])
	m.c.s.helped["ranger"] = true
	m.c._friend("ranger").met = 1
	m.c._friend("ranger").day = 1
	m.c.s.day = 2
	m.last_day = 2
	run(2.5)
	same(m.c.goal().id, "talk", "each day starts with a friend")
	m._talk("leina")
	run(2.5)
	m._close_talk()
	run(0.1)
	same([m.c.goal().id, m.c.goal().who], ["wish", "ranger"], "then Leina has a wish")
	m.goal_old = {}
	m._sleep()
	until(func(): return m.win.is_open())
	tap(JOY_BUTTON_A)
	run(0.2)
	same([m.c.goal().id, m.goal_old.is_empty()], ["talk", true], "the next day begins without a false tick")
	return true


func test_goals_page_starts_at_the_next_step() -> bool:
	var steps := []
	for seen in [[], ["wood"], ["pickaxe"], ["torch"]]:
		for id in seen:
			if id == "wood": m.c.s.seen[id] = true
			else: m.c.s.tools.append(id)
		m._open_bag("")
		m.win.use("tab:goals")
		steps.append(m.win.ui.focus)
		m.win.close()
	same(steps, ["quest:0", "quest:1", "quest:2", "quest:3"], "wood, pickaxe, torch and then the crystal")
	return true


func test_new_adventure() -> bool:
	for id in [the("log_b"), the("oak_smith")]:
		m.c.take(id, m.world.yard.things[id].kind)
		m.world.used(id, Vector2.ZERO)
	run(1.5)
	m.c.add("wood", 9)
	m.c.add("stone", 9)
	m.pos = Vector2(0.4, -0.3)
	m._begin_build("fire", false)
	run(0.1)
	tap(JOY_BUTTON_A)
	var things: int = m.world.yard.things.size()
	m._again()
	run(0.3)
	same([m.c.s.bag.size(), m.c.s.placed.size(), m.c.s.day, m.world.yard.things.size()], [0, 0, 1, things - 1], "bag, buildings and day start over")
	same([m.world.nodes[the("log_b")].visible, m.world.nodes[the("oak_smith")].visible, m.world.other[the("oak_smith")].visible], [true, true, false], "branch and tree stand again, no stump")
	same(m.c.goal_id(), "pickaxe", "the first goal is back")
	return true


func test_new_adventure_while_the_star_falls() -> bool:
	m._falling()
	run(0.4)
	m._again()
	run(3.0)
	same([m.world.nups.visible, m.c.s.nups.come], [false, false], "Nups does not land in the new adventure")
	return true


func test_a_talk_ends_with_its_adventure() -> bool:
	# Another window comes to the front while Leina says thanks. The talk waits behind the pause page and goes on after it.
	# A new adventure that starts from that page knows nothing of it: no talk, and no card about a friend.
	thanks_of_leina()
	lose_focus()
	same([m.win.ui.page, m.talk.step], ["pause", "thanks"], "the pause page, and the talk waits")
	tap(JOY_BUTTON_A)
	same([m.win.is_open(), m.talk.get("step", "")], [false, "thanks"], "the talk goes on")
	lose_focus()
	for i in 3: tap(JOY_BUTTON_DPAD_DOWN)
	tap(JOY_BUTTON_A)
	tap(JOY_BUTTON_DPAD_DOWN)
	same([m.win.ui.page, m.win.ui.focus], ["new", "start_over"], "the question before a new adventure")
	tap(JOY_BUTTON_A, 0.0)
	var cards := 0
	for i in 60:
		m.step(1.0 / 30)
		if m.win.is_open(): cards += 1
	same([m.talk, m.cards, cards, m.c.s.helped], [{}, [], 0, {}], "the new adventure starts without a talk and without a card")
	check(m.world.people.leina.lift < 0.01 and m.world.people.simm.lift < 0.01, "and nobody stands there as in a talk")
	return true


func test_english() -> bool:
	m.c.lang = "en"
	m.win.rebuild()
	var words := JSON.parse_string(FileAccess.get_file_as_string("res://data/text.json")) as Dictionary
	var en := {}
	for k in words: en[words[k].en] = true
	for id in [the("log_b"), "boulder", "bench", "tent", "leina", the("berry_bush_b"), the("oak_smith")]:
		beside(id)
		check(m.hud.v.prompt != null and en.has(m.hud.v.prompt.text), "%s: the sign is English (%s)" % [id, m.hud.v.prompt.text if m.hud.v.prompt else ""])
	check((m.hud.v.goal.text as String).begins_with("Make"), "the goal is English (%s)" % m.hud.v.goal.text)
	m.c.lang = "et"
	return true
