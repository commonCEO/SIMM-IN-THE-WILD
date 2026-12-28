extends Node
# The playable clearing. This script reads the controller, the keyboard and the mouse, moves Simm, and asks:
# camp.gd what is allowed and what it costs, yard.gd where things are, world.gd to show it, hud.gd and window.gd to say it.
# All logic runs in step(dt), so a test can play the game without drawing it.
const Camp := preload("res://camp.gd")
const Yard := preload("res://yard.gd")
const Night := preload("res://night.gd")
const World := preload("res://demo/world.gd")
const Hud := preload("res://ui/hud.gd")
const Pages := preload("res://ui/window.gd")
const Sounds := preload("res://demo/sounds.gd")
const Kit := preload("res://ui/kit.gd")

const WALK := 1.9                        # metres per second
const PLAYBACK := 1.9                    # with this the feet pass under the body at walking speed (actor.gd, step)
const DEAD := 0.22                       # stick play that is ignored while walking
const STICK := 0.40                      # as in the GDD: a menu step needs this much
const FIRST := 0.26                      # as in the GDD: the first repeat of a held direction
const NEXT := 0.085                      # and every repeat after it
const NUPS := 0.13                       # the radius of Nups on the ground
const LOOSE := ["branch", "pebble", "herb", "bush"]
const WORK := ["tree", "boulder"]
const PEOPLE := {"leina": "ranger", "bronkings": "miner"}
const PLACES := {"bench": "bench", "fire": "fire", "furnace": "furnace"}
const ROW_BUILD := ["wall", "window", "floor", "stoneFloor"]           # several of these in a row are normal
const MAP := Rect2(-4.95, -5.75, 10.70, 7.60)                          # what ui/map_camp.jpg shows, in metres
const BUTTON := {JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_LEFT_SHOULDER: "lb", JOY_BUTTON_RIGHT_SHOULDER: "rb", JOY_BUTTON_BACK: "view", JOY_BUTTON_START: "menu",
	JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right"}
const KEY := {KEY_E: "a", KEY_ENTER: "a", KEY_KP_ENTER: "a", KEY_SPACE: "x", KEY_B: "y", KEY_I: "view", KEY_TAB: "view", KEY_ESCAPE: "menu", KEY_R: "lt", KEY_BACKSPACE: "b",
	KEY_W: "up", KEY_S: "down", KEY_A: "left", KEY_D: "right", KEY_UP: "up", KEY_DOWN: "down", KEY_LEFT: "left", KEY_RIGHT: "right"}
const DIR := {"up": Vector2.UP, "down": Vector2.DOWN, "left": Vector2.LEFT, "right": Vector2.RIGHT}

var c
var world: World
var night: Night
var hud: Hud
var win: Pages
var sounds: Sounds
var manual := false                      # a test or the robot calls step() itself

var mode := "title"                      # title | play | build | sleep
var pad := false                         # which pictures the prompts show: controller or keyboard and mouse
var keys := {}                           # what is held down: button name -> source
var stick := Vector2.ZERO
var trigger := {"lt": false, "rt": false}
var repeat := {"dir": Vector2.ZERO, "t": 0.0}

var pos := Vector2(-0.001, -0.032)       # Simm, on the ground
var walked := 0.0
var target := ""
var busy := {}                           # {kind, key, t, d, at, hit}: what Simm's hands are doing
var hits := {}                           # key -> hits so far
var route := PackedVector2Array()        # where the mouse sent Simm
var errand := ""                         # what to do there
var press := false                       # the mouse button is held on the ground
var talk := {}                           # {id, step, say}
var building := {}                       # {id, turn, at, ok, lifted}
var bed := -1                            # the raised bed that the planting page is open for
var star := {}                           # Nups on the way: {at}
var goal_seen := ""
var goal_old := {}                       # the goal that has just been reached, shown with a tick for a moment
var banners := []
var cards := []
var clock := 0.0
var fade := {"p": 0.0, "to": 0.0, "then": Callable()}
var food_show := 0.0
var last_sky := "day"
var last_day := 1
var places := []
var wanted := {}                         # keys of the things that the goal needs now
var started := false
var home := false                        # the night ended without hearts: Simm wakes up in the tent
var _n := 0                              # number for the next built thing


func _ready() -> void:
	c = Camp.new()
	world = World.new()
	add_child(world)
	night = Night.new(c, world.yard)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Hud.new()
	layer.add_child(hud)
	win = Pages.new()
	win.c = c
	win.did.connect(_did)
	layer.add_child(win)
	sounds = Sounds.new()
	add_child(sounds)
	world.people.simm.landed.connect(func() -> void: sounds.play("step"))
	hud.v.frame = false
	hud.v.numbers = true
	_title(false)
	step(0.0)


func _process(dt: float) -> void:
	if not manual: step(minf(dt, 0.1))


func _notification(what: int) -> void:
	# another window is in front: the game waits, so nothing happens while nobody looks
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and not manual and win and mode in ["play", "build"] and not win.is_open():
		_free_keys()
		if mode == "build": _leave_build()
		win.show_page("pause")


# ================================================================ input
func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton:
		pad = true
		if BUTTON.has(e.button_index): _button(BUTTON[e.button_index], e.pressed)
	elif e is InputEventJoypadMotion:
		match e.axis:
			JOY_AXIS_LEFT_X: stick.x = e.axis_value
			JOY_AXIS_LEFT_Y: stick.y = e.axis_value
			JOY_AXIS_TRIGGER_LEFT: _trigger("lt", e.axis_value)
			JOY_AXIS_TRIGGER_RIGHT: _trigger("rt", e.axis_value)
		if absf(e.axis_value) > STICK: pad = true
	elif e is InputEventKey:
		if e.echo: return
		pad = false
		var k: Key = e.physical_keycode if e.physical_keycode != KEY_NONE else e.keycode
		if k >= KEY_1 and k <= KEY_6:
			if e.pressed: _choose(k - KEY_1)
		elif KEY.has(k):
			_button("b" if k == KEY_ESCAPE and (win.is_open() or mode == "build" or not talk.is_empty()) else KEY[k], e.pressed)
			get_viewport().set_input_as_handled()
	elif e is InputEventMouseMotion:
		if e.relative.length() > 1.5: pad = false
		if win.is_open(): win.point(e.position)
	elif e is InputEventMouseButton:
		pad = false
		_mouse(e)


func _trigger(id: String, value: float) -> void:
	var on := value > (0.35 if trigger[id] else 0.55)
	if on == trigger[id]: return
	trigger[id] = on
	_button("x" if id == "rt" and not win.is_open() else id, on)


func _button(b: String, on: bool) -> void:
	if not on:
		keys.erase(b)
		return
	keys[b] = clock
	if DIR.has(b) and win.is_open():
		_step_menu(DIR[b])
		return
	if fade.p > 0.0 or mode == "sleep": return
	if win.is_open():
		win.press(b)
		return
	match mode:
		"play": _play_button(b)
		"build": _build_button(b)


func _free_keys() -> void:
	keys.clear()
	stick = Vector2.ZERO
	press = false
	route.clear()
	errand = ""


func _way() -> Vector2:
	var v := stick if stick.length() > DEAD else Vector2.ZERO
	for d in DIR:
		if keys.has(d) and not (pad and d in ["up"]): v += DIR[d]
	return v.limit_length(1.0)


func _step_menu(d: Vector2) -> void:
	repeat = {"dir": d, "t": FIRST}
	if win.move(d): sounds.play("tick")


func _menu_sticks(dt: float) -> void:
	# a held direction walks through a page: first after 260 ms, then every 85 ms
	var d := Vector2.ZERO
	for q in DIR:
		if keys.has(q): d = DIR[q]
	if stick.length() > STICK: d = Vector2(signf(stick.x), 0) if absf(stick.x) > absf(stick.y) else Vector2(0, signf(stick.y))
	if d == Vector2.ZERO:
		repeat.dir = d
		return
	if d != repeat.dir:
		_step_menu(d)
		return
	repeat.t -= dt
	if repeat.t <= 0.0:
		repeat.t = NEXT
		if win.move(d): sounds.play("tick")


func _play_button(b: String) -> void:
	match b:
		"a": _use(target)
		"x": _tool()
		"y", "view", "up":
			if b == "up" and not pad: return
			_open_bag("home" if b == "y" else "")
		"b":
			if not talk.is_empty(): _close_talk()
		"lb": _turn_tool(-1)
		"rb": _turn_tool(1)
		"lt": _eat()
		"menu":
			_close_talk()
			win.show_page("pause")
			sounds.play("open")


func _build_button(b: String) -> void:
	match b:
		"a": _put()
		"x", "rb": building.turn = posmod(building.turn + 1, 8)
		"lb": building.turn = posmod(building.turn - 1, 8)
		"y":
			if building.lifted: _apart()
		"b", "menu", "view": _leave_build()


func _mouse(e: InputEventMouseButton) -> void:
	if fade.p > 0.0: return
	if win.is_open():
		if e.pressed:
			match e.button_index:
				MOUSE_BUTTON_LEFT: win.click(e.position)
				MOUSE_BUTTON_RIGHT: win.press("b")
				MOUSE_BUTTON_WHEEL_UP: win.move(Vector2.UP)
				MOUSE_BUTTON_WHEEL_DOWN: win.move(Vector2.DOWN)
		return
	if e.button_index == MOUSE_BUTTON_LEFT and not e.pressed:
		press = false
		return
	if not e.pressed: return
	match e.button_index:
		MOUSE_BUTTON_WHEEL_UP: _turn_tool(-1)
		MOUSE_BUTTON_WHEEL_DOWN: _turn_tool(1)
		MOUSE_BUTTON_RIGHT: _button("b" if mode == "build" or not talk.is_empty() else "x", true)
		MOUSE_BUTTON_LEFT: _click(e.position)
	if e.button_index == MOUSE_BUTTON_RIGHT:
		keys.erase("x")
		keys.erase("b")


func _click(at: Vector2) -> void:
	# first the signs on the screen, then the world
	for id in hud.rects:
		if not hud.touch(id).has_point(at): continue
		if id.begins_with("act_"):
			_button(id.substr(4), true)
			keys.erase(id.substr(4))
			return
		if id.begins_with("tool") and mode == "play": return _choose(int(id.substr(4)))
		match id:
			"also":
				_button("x", true)
				keys.erase("x")
				return
			"bag": return _open_bag("")
			"goal":
				sounds.play("open")
				return win.show_page("goals")
			"level":
				sounds.play("open")
				return win.show_page("skills")
	if hud.touch("prompt").has_point(at) and target != "": return _use(target)
	if hud.touch("bubble").has_point(at): return
	if mode == "build": return _put()
	_close_talk()
	press = true
	var key := _under(at)
	var to := world.ground(at)
	errand = key
	if key != "":
		press = false
		if key == target: return _use(key)
		if key == "nups": to = world.nups.at + (pos - world.nups.at).normalized() * 0.5
		else: to = world.yard.stand(key, pos, _there)
	route = world.yard.path(pos, to)


func _under(at: Vector2) -> String:
	# the thing under the mouse: near its foot or its middle on the screen
	var best := ""
	var d := 70.0 * hud.u()
	for key in world.yard.things:
		if not _there(key): continue
		var t: Dictionary = world.yard.things[key]
		var foot := world.screen(Vector3(t.at.x, 0.05, t.at.y))
		var top := world.over(key)
		var q := Geometry2D.get_closest_point_to_segment(at, foot, foot.lerp(top, 0.8)).distance_to(at)
		if q < d:
			d = q
			best = key
	if world.nups.visible:
		var q := world.screen(Vector3(world.nups.at.x, 0.3, world.nups.at.y)).distance_to(at)
		if q < d: best = "nups"
	return best


# ================================================================ every frame
func step(dt: float) -> void:
	clock += dt
	if fade.p != fade.to:
		fade.p = move_toward(fade.p, fade.to, dt / 0.55)
		if fade.p == fade.to and (fade.then as Callable).is_valid():
			var f: Callable = fade.then
			fade.then = Callable()
			f.call()
	# the only place that opens a card, so none gets lost behind another page
	if cards.size() and mode == "play" and not win.is_open() and fade.p == 0.0: _next_card()
	if win.is_open():
		win.step(dt)
		_menu_sticks(dt)
	elif mode in ["play", "build"] and fade.p == 0.0:
		_walk(dt)
		_hands(dt)
		_time(dt)
		_night(dt)
		_aim()
		if mode == "build": _ghost()
		elif keys.has("a") and busy.is_empty() and talk.is_empty() and clock - keys.a > 0.35 and world.yard.things.has(target) and world.yard.things[target].kind in LOOSE + WORK and _can(target): _use(target)
	else: world.people.simm.play("idle")
	_friends(dt)
	_nups(dt)
	world.hold_tool(_in_hand())
	world.creatures(night.list, c.s.tufts)
	world.step(dt)
	_say(dt)


func _in_hand() -> String:
	# The chosen tool, but free hands for building, for a talk and for petting. A lit torch stays.
	var id: String = c.tool_id()
	if id != "torch" and (mode == "build" or not talk.is_empty() or world.nups.joy > 0.0): return ""
	return id


func _walk(dt: float) -> void:
	var simm = world.people.simm
	var way := _way()
	if way != Vector2.ZERO:
		route.clear()
		errand = ""
		press = false
	elif press and fmod(clock, 0.2) < dt:
		route = world.yard.path(pos, world.ground(get_viewport().get_mouse_position()))
	if route.size():
		var d := route[0] - pos
		if d.length() < 0.06:
			route.remove_at(0)
			if route.is_empty() and errand != "": _arrive()
		else: way = d.normalized() * clampf(d.length() / 0.12, 0.35, 1.0)
	if not busy.is_empty() and (busy.t < busy.d * 0.7 or way == Vector2.ZERO): way = Vector2.ZERO
	elif way != Vector2.ZERO: busy = {}
	if way == Vector2.ZERO:
		if busy.is_empty(): simm.play("idle")
		simm.rig.stance = move_toward(simm.rig.stance, 1.0, dt * 3.0)
		return
	simm.face(way)
	simm.play("walk", PLAYBACK * way.length())
	simm.rig.stance = move_toward(simm.rig.stance, 0.35, dt * 5.0)
	var old := pos
	pos = world.yard.walk(pos, way * WALK * dt)
	walked += pos.distance_to(old)
	if route.size() and pos.distance_to(old) < 0.15 * WALK * dt: route.remove_at(0)      # something is in the way


func _arrive() -> void:
	var key := errand
	errand = ""
	_aim()
	if key != "" and (key == target or _reach(key)): _use(key)


func _reach(key: String) -> bool:
	if key == "nups": return world.nups.visible and world.nups.at.distance_to(pos) < 0.8
	return world.yard.things.has(key) and _there(key) and world.yard.gap(key, pos) <= Yard.REACH


func _there(key: String) -> bool:
	return c.is_there(key) and not (busy.get("key", "") == key and busy.get("over", false))


func _aim() -> void:
	# the one thing the A button works on now
	# a new friend comes first, an old one never stands in the way of work
	var more := {"nups": {"at": world.nups.at, "r": 0.17, "add": 0.24 if c.s.nups.friend else -0.5}} if world.nups.visible and star.is_empty() else {}
	var ahead: Vector2 = Vector2(sin(world.people.simm.want), cos(world.people.simm.want))
	target = world.yard.pick(pos, ahead, _there, target, more, wanted)
	if not talk.is_empty() and not _reach_far(talk.id): _close_talk()
	places = []
	for key in world.yard.things:
		var k: String = PLACES.get(world.yard.things[key].kind, "")
		if k != "" and not places.has(k) and world.yard.gap(key, pos) < 1.1: places.append(k)


func _reach_far(id: String) -> bool:
	return world.yard.gap(id, pos) <= Yard.REACH + 0.35


# ================================================================ doing things
func _can(key: String) -> bool:
	return c.can_work(world.yard.things[key].kind) == ""


func _placed(key: String) -> int:
	for i in c.s.placed.size():
		if c.s.placed[i].get("key", "") == key: return i
	return -1


func _use(key: String) -> void:
	if key == "" or not busy.is_empty(): return
	if not talk.is_empty(): return _talk_on()
	if key == "nups": return _hello()
	var t: Dictionary = world.yard.things[key]
	world.people.simm.face(t.at - pos)
	if t.kind in LOOSE: return _start("pick", key)
	if t.kind in WORK:
		if not _can(key): return _no(c.can_work(t.kind), "pickaxe" if t.kind == "boulder" else "axe")
		if c.take_tool(t.kind): _show_tool()
		return _start("work", key)
	match t.kind:
		"bench": _open_bag("")
		"tent": _sleep()
		"leina", "bronkings": _talk(key)
		"fire": _open_bag("food")
		"furnace": _open_bag("", "slab")
		"bed": _sleep()
		"chest":
			_free_keys()
			world.shake(key)
			sounds.play("open")
			win.open_chest(_placed(key))
		"garden": _garden(key)


func _start(kind: String, key: String) -> void:
	var g: Dictionary = {"pick": {"d": 0.46, "at": 0.22}, "work": {"d": 0.56, "at": 0.31}, "swing": {"d": 0.50, "at": 0.24}}[kind]
	busy = {"kind": kind, "key": key, "t": 0.0, "d": g.d, "at": g.at, "hit": false}
	route.clear()
	if kind == "pick":
		world.people.simm.player.stop()
		world.people.simm.act = ""
		world.people.simm.play("gather", 1.7)


func _hands(dt: float) -> void:
	var rig = world.people.simm.rig
	rig.bend = []
	if busy.is_empty(): return
	busy.t += dt
	var p: float = busy.t / busy.d
	if busy.kind == "pick":
		# the untouched gather action, with a deeper bend of the back so the hand comes down to the ground
		var b := sin(clampf(p, 0.0, 1.0) * PI)
		rig.bend = [[world.people.simm.bone("spine"), Quaternion(Vector3.RIGHT, deg_to_rad(24.0 * b))], [world.people.simm.bone("upper_arm_r"), Quaternion(Vector3.RIGHT, deg_to_rad(18.0 * b))]]
	else:
		_swing(p)
	if not busy.hit and busy.t >= busy.at:
		busy.hit = true
		if busy.kind == "pick": _take(busy.key)
		elif busy.kind == "work": _hit(busy.key)
		elif busy.kind == "swing": _shoo()
	if busy.t >= busy.d:
		busy = {}
		rig.bend = []


func _swing(p: float) -> void:
	# wind up over the shoulder, come down fast, stay a moment, go back
	var low := -50.0 if world.yard.things.get(busy.key, {}).get("kind", "") == "boulder" else -66.0
	var arm := 0.0
	var wrist := 0.0
	var back := 0.0
	if p < 0.36:
		var q := smoothstep(0.0, 1.0, p / 0.36)
		arm = -142.0 * q
		wrist = -18.0 * q
		back = -7.0 * q
	elif p < 0.55:
		var q := pow((p - 0.36) / 0.19, 2.0)
		arm = lerpf(-142.0, low, q)
		wrist = lerpf(-18.0, 34.0, q)
		back = lerpf(-7.0, 15.0, q)
	elif p < 0.70:
		arm = low + 5.0 * sin((p - 0.55) * 40.0)
		wrist = 34.0
		back = 15.0
	else:
		var q := smoothstep(0.0, 1.0, (p - 0.70) / 0.30)
		arm = low * (1.0 - q)
		wrist = 34.0 * (1.0 - q)
		back = 15.0 * (1.0 - q)
	var s = world.people.simm
	s.rig.bend = [[s.bone("spine"), Quaternion(Vector3.RIGHT, deg_to_rad(back))], [s.bone("upper_arm_r"), Quaternion(Vector3.RIGHT, deg_to_rad(arm))], [s.bone("hand_r"), Quaternion(Vector3.RIGHT, deg_to_rad(wrist))]]


func _take(key: String) -> void:
	var t: Dictionary = world.yard.things[key]
	var first: bool = not c.s.seen.has(_gives(t.kind))
	var r: Dictionary = c.take(key, t.kind)
	if not r.ok: return _no("use_chest", "chest")
	var from := world.screen(Vector3(t.at.x, 0.2, t.at.y))
	world.used(key, pos)
	sounds.play({"branch": "wood", "pebble": "stone"}.get(t.kind, "leaf"))
	_loot(r, from, first)


func _gives(kind: String) -> String:
	return c.data.gather[kind].item if c.data.gather.has(kind) else c.data.loose[kind].item


func _hit(key: String) -> void:
	var t: Dictionary = world.yard.things[key]
	var side: Vector2 = t.at + (pos - t.at).normalized() * 0.3
	var at := Vector3(side.x, 0.65 if t.kind == "tree" else 0.45, side.y)
	hits[key] = int(hits.get(key, 0)) + c.power(t.kind)
	sounds.play("chop" if t.kind == "tree" else "mine")
	world.chips(at, Color("b98a4e") if t.kind == "tree" else Color("a8a294"), 8)
	if t.kind == "tree": world.chips(Vector3(t.at.x, 1.7, t.at.y + 0.3), Color("8fae35"), 6, 0.5, 0.07)
	if hits[key] < int(c.data.gather[t.kind].hits): return world.shake(key)
	var first: bool = not c.s.seen.has(_gives(t.kind))
	var r: Dictionary = c.take(key, t.kind)
	if not r.ok:
		hits[key] = int(c.data.gather[t.kind].hits) - 1
		return _no("use_chest", "chest")
	hits.erase(key)
	world.used(key, pos)
	sounds.play("fall" if t.kind == "tree" else "crack")
	_loot(r, world.screen(at), first)


func _loot(r: Dictionary, from: Vector2, first := false) -> void:
	# It flies into the bag, and beside the bag stands how many there were
	for i in mini(3, int(r.n)): hud.v.flying.append({"pic": r.id, "from": from + Vector2(14 * i - 14, -10 * i), "p": -0.12 * i})
	_row(r.id, "", first, false, int(r.n))
	if first: sounds.play("find")
	if r.get("level_up", false): _level_up()


func _name(id: String) -> String:
	return (c.item_name(id) as String).replace("\n", " ")


func _row(pic: String, text: String, first := false, bad := false, n := 0) -> void:
	# the same thing again counts up in its own line
	if n > 0:
		for q in hud.v.rows:
			if q.pic == pic and q.get("n", 0) > 0:
				q.n += n
				q.text = "+%d  %s" % [q.n, _name(pic)]
				q.t = maxf(q.t, 2.6)
				return
		text = "+%d  %s" % [n, _name(pic)]
	hud.v.rows.append({"pic": pic, "text": text, "a": 1.0, "t": 2.6 if not first else 3.6, "new": first, "bad": bad, "n": n})
	if hud.v.rows.size() > 4: hud.v.rows.remove_at(0)


func _no(why: String, pic := "") -> void:
	sounds.play("no")
	for q in hud.v.rows:
		if q.bad and q.text == c.say(why):
			q.t = 2.2
			return
	_row(pic, c.say(why), false, true)


func _tool() -> void:
	# X, the right trigger, the space bar: the tool in the hand, or lift what was built
	if not talk.is_empty() or not busy.is_empty(): return
	var e := night.near(pos)
	if not e.is_empty():                 # as in 0.6 a creature comes before everything else, and any tool will do
		world.people.simm.face(e.at - pos)
		_start("swing", "")
		return sounds.play("swing")
	if target != "" and target != "nups":
		if world.yard.things[target].get("built", false): return _lift(target)
		if world.yard.things[target].kind in WORK: return _use(target)
	if c.tool_id() in ["axe", "pickaxe"]:
		_start("swing", "")
		sounds.play("swing")


func _choose(i: int) -> void:
	if win.is_open() or mode != "play": return
	if not c.s.tools.has(c.data.tools[i].id): return _no("b_first", c.data.tools[i].id)
	c.s.tool = i
	_show_tool()


func _turn_tool(d: int) -> void:
	if mode == "build": return _build_button("rb" if d > 0 else "lb")
	c.choose_tool(d)
	_show_tool()


func _show_tool() -> void:
	hud.v.tool_show = 1.8
	sounds.play("tick")


func _eat() -> void:
	var f: String = c.food_in_bag()
	var r: Dictionary = c.eat()
	food_show = 3.0
	if not r.ok: return _no(r.why, "roast" if f == "" else f)
	sounds.play("eat")
	_row(r.id, c.say("eat") + "!")


# ================================================================ windows
func _open_bag(filter: String, first := "") -> void:
	_close_talk()
	win.ui.places = places
	sounds.play("open")
	win.open_bag(first if first != "" else c.goal_id())
	if filter != "": win._filter(filter)
	_marks()


func _marks() -> void:
	var goal := ""
	for k in c.wanted(): goal = k
	var list := [{"id": "leina", "at": Vector2(-1.007, -3.248), "pic": "face_leina"}, {"id": "bronkings", "at": Vector2(2.853, -0.906), "pic": "face_bronkings"}, {"id": "bench", "at": Vector2(1.14, -2.24), "pic": "bench"}, {"id": "tent", "at": Vector2(-1.74, -1.65), "pic": "tent"}]
	for p in c.s.placed:
		if p.id in ["fire", "garden", "chest", "furnace"]: list.append({"id": p.id, "at": p.at, "pic": p.id})
	if world.nups.visible: list.append({"id": "nups", "at": world.nups.at, "pic": "face_nups"})
	list.append({"id": "simm", "at": pos, "pic": "face_simm", "you": true})
	win.ui.marks = list.map(func(m): return {"at": ((m.at as Vector2) - MAP.position) / MAP.size, "pic": m.pic, "you": m.get("you", false), "goal": m.id == goal})


func _did(what: String, arg: String) -> void:
	# what happened in a window
	match what:
		"moved":
			if arg.begins_with("tab:"):
				sounds.play("tick")
				_marks()
		"closed": sounds.play("close")
		"learned": sounds.play("level")
		"no": sounds.play("no")
		"ate": sounds.play("eat")
		"moved_stack": sounds.play("lift")
		"made":
			sounds.play("craft")
			if arg in ["pickaxe", "torch"]:
				_banner({"pic": arg, "title": c.say("c_" + arg), "sub": c.say("c_%s2" % arg)})
				# the new tool is in the hand at once
				if c.s.tools.has(arg):
					for i in c.data.tools.size():
						if c.data.tools[i].id == arg: c.s.tool = i
		"level": _level_up()
		"option":
			sounds.on = c.options.sound
			if arg == "size": hud.scale_ui = [1.0, 1.14, 1.28][c.options.size]
			sounds.play("tick")
		"plant": _plant(arg)
		"build": _begin_build(arg, false)
		"go_on", "play":
			sounds.play("open")
			if mode == "title": _begin()
		"ok": sounds.play("close")
		"stop":
			cards.clear()
			_title(true)
		"start_over": _again()


func _title(saved: bool) -> void:
	mode = "title"
	_free_keys()
	win.ui.saved = saved
	win.show_page("title")


func _begin() -> void:
	mode = "play"
	started = true
	_free_keys()


func _again() -> void:
	# a new adventure: everything stands where the painting has it
	c.fresh()
	night.clear()
	night.came = -1
	home = false
	for key in world.yard.things.keys():
		if world.yard.things[key].get("built", false): world.remove_piece(key)
		elif world.home.has(key): world.back(key)
	pos = Vector2(-0.001, -0.032)
	world.people.simm.want = deg_to_rad(42.0)
	world.nups.visible = false
	world.nups.joy = 0.0
	world.nups.wave = 0.0
	for list in [hud.v.rows, hud.v.sparks, hud.v.flying]: list.clear()
	hits.clear()
	banners.clear()
	cards.clear()
	talk = {}                            # without _close_talk(), which would keep the card of a friend for later
	busy = {}
	star = {}
	goal_seen = ""
	walked = 0.0
	last_day = 1
	last_sky = "day"
	_begin()


func _card(d: Dictionary) -> void:
	# It waits until no page is open and nothing fades: step() shows it
	cards.append(d)


func _next_card() -> void:
	_free_keys()
	win.ui.places = []
	win.open_card(cards.pop_front())
	sounds.play("good")


func _banner(d: Dictionary) -> void:
	banners.append(d.merged({"t": 0.0, "d": 3.4}))


func _level_up() -> void:
	_banner({"sign": "star", "title": c.say("c_level"), "sub": c.say("c_level2")})
	hud.v.sparks.append({"at": Vector2(80, 90) * hud.u(), "p": 0.0, "kind": "star"})
	sounds.play("level")


# ================================================================ building, lifting, planting
func _begin_build(id: String, lifted: bool, turn := 0) -> void:
	mode = "build"
	building = {"id": id, "turn": turn, "at": pos, "ok": false, "lifted": lifted}
	_free_keys()
	var simm = world.people.simm
	simm.face(world.yard.clear_way(id, pos, Vector2(sin(simm.want), cos(simm.want)), turn, _there, _bodies()))
	_ghost()


func _bodies() -> Array:
	return [pos, world.nups.at] if world.nups.visible else [pos]


func _ghost() -> void:
	var simm = world.people.simm
	var ahead := Vector2(sin(simm.want), cos(simm.want))
	building.at = world.yard.in_front(building.id, pos, ahead, building.turn)
	if not pad:
		var m := world.ground(get_viewport().get_mouse_position())
		if building.get("mouse", false) or m.distance_to(building.get("mouse_at", m)) > 0.12:
			building.mouse = true
			building.at = (pos + (m - pos).limit_length(1.9)).snapped(Vector2(Yard.GRID, Yard.GRID))
		if not building.has("mouse_at"): building["mouse_at"] = m
	building.ok = world.yard.fits(building.id, building.at, building.turn, _there, _bodies())
	world.show_ghost(building.id, building.at, building.turn, building.ok)


func _put() -> void:
	if not building.ok: return _no("no_room", building.id)
	var id: String = building.id
	var up := false
	if building.lifted: c.put_down(building.at, building.turn)
	else: up = c.place(id, building.at, building.turn).get("level_up", false)
	_n += 1
	var p: Dictionary = c.s.placed[-1]
	p["key"] = "built_%d" % _n
	world.add_piece(p.key, id, building.at, building.turn)
	sounds.play("place")
	world.chips(Vector3(building.at.x, 0.1, building.at.y), Color("c9a878"), 7, 0.9, 0.05)
	var lifted: bool = building.lifted
	if not lifted and id in ROW_BUILD and c.status(id, []).act == "build": return
	_leave_build()
	if not lifted and id in ["fire", "garden"]: _banner({"pic": id, "title": c.say("c_" + id), "sub": c.say("c_%s2" % id)})
	if up: _level_up()


func _leave_build() -> void:
	if building.get("lifted", false) and not c.s.carry.is_empty():
		# lifted and not put down: it goes back to where it stood
		var p: Dictionary = c.s.carry
		c.put_back()
		world.add_piece(p.key, p.id, p.at, p.turn)
		# whoever stands on its place steps aside
		pos = world.yard.step_aside(p.key, pos, _there)
		if world.nups.visible: world.nups.at = world.yard.step_aside(p.key, world.nups.at, _there, NUPS)
	building = {}
	world.hide_ghost()
	mode = "play"
	sounds.play("close")


func _lift(key: String) -> void:
	var i := _placed(key)
	if i < 0: return
	var why: String = c.can_lift(i)
	if why != "": return _no(why, c.s.placed[i].crop)
	var p: Dictionary = c.s.placed[i]
	c.lift(i)
	world.remove_piece(key)
	sounds.play("lift")
	_begin_build(p.id, true, p.turn)


func _apart() -> void:
	var at := world.screen(Vector3(building.at.x, 0.3, building.at.y))
	var r: Dictionary = c.take_apart()
	if not r.ok: return _no("use_chest", "chest")
	building.lifted = false
	_leave_build()
	sounds.play("crack")
	world.chips(Vector3(pos.x, 0.4, pos.y), Color("c9a878"), 12, 1.6, 0.06)
	for k in r.back: _loot({"id": k, "n": int(r.back[k])}, at)


func _garden(key: String) -> void:
	var i := _placed(key)
	if i < 0: return
	if c.s.placed[i].get("crop", "") == "":
		bed = i
		_free_keys()
		win.show_page("plant")
		sounds.play("open")
		return
	if c.progress(i) < 1.0: return _no("still_growing", c.s.placed[i].crop)
	var r: Dictionary = c.harvest_bed(i)
	if not r.ok: return _no("use_chest", "chest")
	sounds.play("leaf")
	_loot(r, world.over(key))


func _plant(crop: String) -> void:
	if bed < 0 or bed >= c.s.placed.size(): return
	if c.plant(bed, crop):
		sounds.play("leaf")
		var at: Vector2 = c.s.placed[bed].at
		world.chips(Vector3(at.x, 0.2, at.y), Color("7a5232"), 9, 0.8, 0.045)
	bed = -1


# ================================================================ day, night and sleep
func _time(dt: float) -> void:
	if c.advance(dt): _level_up()
	var sky: String = c.sky().sky
	if sky != last_sky:
		if sky == "dusk": _banner({"sign": "moon", "title": c.say("dusk"), "sub": c.say("g_rest")})
		last_sky = sky
	if c.s.day != last_day:
		last_day = c.s.day
		_banner({"sign": "sun", "title": c.say("day", str(c.s.day)), "sub": ""})
		_grow_back()
	if c.nups_comes(): _falling()


func _grow_back() -> void:
	for key in c.s.gone.keys():
		if int(c.s.gone[key]) <= c.s.day:
			c.s.gone.erase(key)
			world.back(key)


func _lamps() -> Array:
	# every light that keeps the creatures away: what burns in the clearing and the torch in the hand
	var out := []
	for l in world.lights: out.append({"at": Vector2(world.home[l[3]].origin.x, world.home[l[3]].origin.z), "r": Night.light_of(l[2])})
	if _in_hand() == "torch": out.append({"at": pos, "r": Night.TORCH})
	return out


func _night(dt: float) -> void:
	for e in night.step(dt, pos, _lamps(), not talk.is_empty() or mode == "build"):
		match e.kind:
			"night": _banner({"sign": "moon", "title": c.say("night"), "sub": c.say("calm" if e.calm else "night2")})
			"oh": sounds.play("moss")
			"mist": sounds.play("mist")
			"touch":
				sounds.play("ouch")
				world.people.simm.fright = 1.0
				hud.v.ouch = 1.0
				if c.hurt(1): return _tired()
	for i in range(c.s.tufts.size() - 1, -1, -1):
		var f: Dictionary = c.s.tufts[i]
		if pos.distance_to(f.at) > 0.55:
			f.erase("told")
			continue
		var new: Array = f.items.keys().filter(func(id): return not c.s.seen.has(id))
		var r: Dictionary = c.pick_tuft(i)
		if r.ok:
			for id in r.items: _loot({"id": id, "n": r.items[id]}, world.screen(Vector3(f.at.x, 0.2, f.at.y)), id in new)
			sounds.play("leaf")
		elif not f.has("told"):
			f["told"] = true
			_no(r.why)


func _shoo() -> void:
	# the swing comes down
	var r: Dictionary = night.hit(pos)
	if r.is_empty(): return
	world.chips(Vector3(r.at.x, 0.3, r.at.y), Color("8aa83c"), 12, 1.5, 0.05)
	sounds.play("leaf")
	if not r.last: return
	c.s.tufts.append({"at": r.at, "items": Night.LEFT.duplicate()})
	if c.gain(Night.XP): _level_up()


func _tired() -> void:
	# No heart is left. updateDeath() in 0.6: the next morning at home, healthy, with everything still there
	_close_talk()
	if mode == "build": _leave_build()
	busy = {}
	route.clear()
	home = true
	_sleep()


func _sleep() -> void:
	mode = "sleep"
	_free_keys()
	banners.clear()
	sounds.play("sleep")
	fade = {"p": 0.001, "to": 1.0, "then": _morning}


func _morning() -> void:
	var r: Dictionary = c.rest()
	last_day = c.s.day
	last_sky = "day"
	_grow_back()
	var tiles := []
	for n in r.news:
		match n.kind:
			"ripe": tiles.append({"pic": n.pic, "sign": "news"})
			"grew": tiles.append({"pic": n.pic, "sign": "sprout"})
			"gift": tiles.append({"pic": n.pic, "n": n.n, "face": "face_leina" if n.who == "ranger" else "face_bronkings"})
			"back": tiles.append({"pic": "leaf", "sign": "sprout"})
	for id in r.made: tiles.append({"pic": c.output(id), "sign": "tick"})
	night.clear()
	var bed_ := target
	if home:                             # where everybody gets up who slept in the tent
		for key in world.yard.things:
			if world.yard.things[key].kind == "tent": bed_ = key
		pos = world.yard.stand(bed_, pos)
	_get_up(bed_)
	var sub: String = c.say("all_there") if home else c.say("day", str(c.s.day))
	home = false
	mode = "play"
	world.set_hour(0.0, 0.0)
	fade = {"p": 1.0, "to": 0.0, "then": func() -> void: _card({"sign": "sun", "title": c.say("c_morning"), "sub": sub, "tiles": tiles, "stop": true})}


func _get_up(bed: String) -> void:
	# Simm gets up a step away from the bed, towards the middle of the clearing. Whoever still taps A does not fall asleep again.
	if not world.yard.things.has(bed): return
	for q in world.yard.path(pos, Vector2(0.4, -0.6)):
		while pos.distance_to(q) > 0.05 and world.yard.gap(bed, pos) < Yard.REACH + 0.15: pos = pos.move_toward(q, 0.05)
	world.people.simm.face(Vector2(0.15, 1.0))


# ================================================================ friends
func _talk(id: String) -> void:
	var g: Dictionary = c.greet(PEOPLE[id])
	talk = {"id": id, "line": g.line, "step": "line" if g.line != "" else "wish", "bump": 1.0 if g.first else 0.0, "shown": 0.0}
	if g.first: _spark(id, "flower")
	sounds.play("hello_" + id)


func _talk_on() -> void:
	# A was pressed twice in a row: the words stay, so that they can be read
	if talk.shown < 0.3: return
	talk.shown = 0.0
	# A while the bubble is open: the next thing that is said, or give, or good bye
	var who: String = PEOPLE[talk.id]
	if talk.step == "line":
		if c.wish(who).is_empty(): return _close_talk()
		talk.step = "wish"
		return sounds.play("hello_" + talk.id)
	if talk.step == "wish" and c.can_grant(who):
		var had: bool = c.s.helped.get(who, false)
		var r: Dictionary = c.grant(who)
		if not r.ok: return _no("use_chest", "chest")
		talk.step = "thanks"
		talk.bump = 1.0
		talk["kind"] = r.kind
		for i in 5: hud.v.sparks.append({"at": world.over(talk.id) + Vector2(0, -30), "p": -0.10 * i, "kind": "heart" if i % 2 else "flower", "dx": -70.0 + 35.0 * i})
		for k in r.reward: _loot({"id": k, "n": int(r.reward[k])}, world.over(talk.id), not c.s.seen.has(k))
		sounds.play("good")
		if r.get("level_up", false): _level_up()
		if not had and r.kind == "big": talk["friend"] = true
		return
	_close_talk()


func _close_talk() -> void:
	if talk.is_empty(): return
	var t := talk
	talk = {}
	if t.get("friend", false): _card({"pic": "face_" + t.id, "title": c.say("c_" + t.id), "sub": c.say("c_friend2"), "tiles": []})


func _spark(id: String, kind: String) -> void:
	hud.v.sparks.append({"at": world.over(id) + Vector2(0, -20), "p": 0.0, "kind": kind})


func _friends(dt: float) -> void:
	# they look at Simm who comes near, and go back to what they were doing
	for id in PEOPLE:
		var a = world.people[id]
		var at: Vector2 = world.yard.things[id].at
		var near := at.distance_to(pos) < 1.9 and mode != "title"
		if near: a.face(pos - at)
		else: a.want = a.rest
		a.speaks = talk.get("id", "") == id
		a.play("talk" if a.speaks and talk.get("age", 0.0) < 1.6 else "idle")
	if not talk.is_empty():
		talk["age"] = talk.get("age", 0.0) + dt
		talk.shown += dt
	var s = world.people.simm
	s.position = Vector3(pos.x, 0.0, pos.y)
	s.speaks = not talk.is_empty()
	if s.speaks and _way() == Vector2.ZERO: s.face(world.yard.things[talk.id].at - pos)


func _falling() -> void:
	# a falling star comes down on free ground near Simm, never on Simm
	var best := Vector2(0.3, -1.4)
	var d := INF
	for i in 16:
		var q := pos + Vector2.RIGHT.rotated(i * TAU / 16) * 1.5
		if world.yard.free_at(q, 0.55) and q.distance_to(Vector2(0.4, -1.2)) < d:
			d = q.distance_to(Vector2(0.4, -1.2))
			best = q
	star = {"at": best}
	_banner({"id": "fall", "pic": "star", "title": c.say("nups_falls"), "sub": ""})
	sounds.play("star")
	world.fall(best, func() -> void:
		if star.get("at") != best: return                  # a new adventure has begun meanwhile
		star = {}
		world.nups.at = best
		world.nups.visible = true
		world.nups.wave = 2.5
		sounds.play("nups"))


func _hello() -> void:
	world.people.simm.face(world.nups.at - pos)
	world.nups.face(pos - world.nups.at)
	if not c.s.nups.friend:
		var first: bool = not c.s.seen.has("star")
		var r: Dictionary = c.greet_nups()
		if not r.ok: return _no("use_chest", "chest")
		banners = banners.filter(func(b): return b.get("id", "") != "fall")      # it is here already
		world.nups.wave = 1.5
		sounds.play("nups")
		_loot(r, world.over("nups"), first)
		_card({"pic": "face_nups", "title": c.say("c_nups"), "sub": c.say("c_nups2"), "tiles": [{"pic": "star", "n": 6}]})
		return
	c.pet()
	world.nups.joy = 1.5
	for i in 3: hud.v.sparks.append({"at": world.over("nups"), "p": -0.18 * i, "kind": "heart", "dx": -34.0 + 34.0 * i})
	sounds.play("purr")


func _nups(dt: float) -> void:
	var n := world.nups
	if not n.visible: return
	var way := pos - n.at
	n.moving = false
	if way.length() < 2.4: n.face(way)
	if not c.s.nups.friend or n.joy > 0.0 or mode == "title" or win.is_open(): return
	# it follows with a little distance and hops, and stands aside when Simm walks into it
	if way.length() > 1.15 or (n.moving and way.length() > 0.85):
		n.moving = true
		n.at = world.yard.push(n.at + way.normalized() * dt * minf(2.3, 0.9 + way.length()), NUPS)
		if way.length() > 4.0: n.at = world.yard.push(pos - way.normalized() * 1.2, NUPS)
	elif way.length() < 0.42: n.at = world.yard.push(n.at - (way.normalized() if way != Vector2.ZERO else Vector2.UP) * dt * 1.6, NUPS)
	var me := world.yard.push(pos) as Vector2
	if me != pos: pos = me


# ================================================================ what the screen says
func _say(dt: float) -> void:
	var v := hud.v
	var s: Dictionary = c.s
	win.ui.pad = pad
	v.pad = pad
	v.hide = mode == "title" or (win.is_open() and win.ui.page != "card")
	v.fade = fade.p
	v.level = s.level
	v.xp = float(s.xp) / (s.level * float(c.data.level_step))
	v.heads = {}
	for id in world.people: v.heads[id] = world.face_rect(id)
	if world.nups.visible: v.heads["nups"] = world.face_rect("nups")
	v.points = s.points
	v.hearts = s.health
	v.ouch = maxf(0.0, v.ouch - dt / 0.6)
	v.max_hearts = c.max_health()
	v.food = s.food
	food_show = maxf(0.0, food_show - dt)
	v.food_show = move_toward(v.food_show, 1.0 if s.food < 70.0 or food_show > 0.0 else 0.0, dt * 4.0)
	var sky: Dictionary = c.sky()
	v.sky = sky.sky
	v.sky_left = sky.left
	v.tools = c.data.tools.map(func(t): return {"pic": "bow_arrow" if t.id == "bow" else t.id, "have": s.tools.has(t.id)})
	v.tool = s.tool
	v.tool_name = c.item_name(c.tool_id())
	v.tool_show = maxf(0.0, v.tool_show - dt)
	if v.bag == null: v.bag = {"bump": 0.0}
	v.bag = {"used": c.used(), "slots": s.slots, "bump": maxf(0.0, v.bag.bump - dt * 4.0), "new": not s.new.is_empty()}
	for f in v.flying.duplicate():
		f.p += dt / 0.55
		if f.p >= 1.0:
			v.flying.erase(f)
			v.bag.bump = 1.0
	for q in v.rows.duplicate():
		q.t -= dt
		q.a = clampf(q.t / 0.4, 0.0, 1.0)
		if q.t <= 0.0: v.rows.erase(q)
	for q in v.sparks.duplicate():
		q.p += dt / 1.1
		if q.p >= 1.0: v.sparks.erase(q)
	_say_goal(dt)
	_say_banner(dt)
	_say_prompt()
	_say_rings()
	_hour()


func _say_goal(dt: float) -> void:
	var g: Dictionary = c.goal()
	var id: String = g.get("id", "") + g.get("step", "") + g.get("who", "")
	if id != goal_seen:
		var missed: bool = goal_seen.begins_with("wish") and int(c.friend(goal_seen.substr(4)).wish) != c.s.day      # a new day came first
		if goal_seen != "" and hud.v.goal != null and started and not missed:
			goal_old = (hud.v.goal as Dictionary).merged({"done": 0.01, "t": 1.7}, true)
			goal_old.need = []
		goal_seen = id
	if not goal_old.is_empty():
		goal_old.t -= dt
		goal_old.done = clampf((1.7 - goal_old.t) * 5.0, 0.0, 1.0)
		if goal_old.t <= 0.0: goal_old = {}
	hud.v.goal = goal_old if not goal_old.is_empty() else null if g.is_empty() else {"pic": g.pic, "text": g.text, "need": g.need}


func _say_banner(dt: float) -> void:
	hud.v.banner = null
	if banners.is_empty() or win.is_open() or fade.p > 0.0 or not talk.is_empty(): return
	var b: Dictionary = banners[0]
	b.t += dt
	b["a"] = clampf(minf(b.t / 0.22, (b.d - b.t) / 0.3), 0.0, 1.0)
	hud.v.banner = b
	if b.t >= b.d: banners.remove_at(0)


func _say_prompt() -> void:
	var v := hud.v
	v.prompt = null
	v.bubble = null
	v.legend = []
	if mode == "title" or win.is_open() or fade.p > 0.0: return
	if mode == "build":
		v.legend = [{"key": "a", "text": c.say("put") if building.ok else c.say("no_room"), "on": building.ok}, {"key": "x", "text": c.say("turn")}]
		if building.lifted: v.legend.append({"key": "y", "text": c.say("apart")})
		v.legend.append({"key": "b", "text": c.say("back_up") if building.lifted else c.say("back")})
		return
	if not talk.is_empty(): return _say_talk()
	if walked < 0.6 and route.is_empty():
		v.prompt = {"at": world.over("simm"), "who": "simm", "key": "ls", "text": c.say("h_move")}
		return
	if target == "": return
	var p := {"at": world.over(target), "who": target, "key": "a", "text": ""}
	if target == "nups": p.text = c.say("pet" if c.s.nups.friend else "greet")
	else:
		var t: Dictionary = world.yard.things[target]
		match t.kind:
			"branch", "pebble": p.text = c.say("take")
			"herb", "bush": p.text = c.say("pick")
			"tree", "boulder":
				var lack: String = c.can_work(t.kind)
				p.text = c.say(lack if lack != "" else "chop" if t.kind == "tree" else "mine")
				if lack != "":
					p.key = ""
					p["pic"] = "axe" if t.kind == "tree" else "pickaxe"
				elif hits.has(target): p["hits"] = [hits[target], c.data.gather[t.kind].hits]
			"bench": p.text = c.say("craft")
			"tent": p.text = c.say("rest")
			"leina", "bronkings": p.text = c.say("talk")
			"fire": p.text = c.say("cook")
			"furnace": p.text = c.say("smelt")
			"bed": p.text = c.say("rest")
			"chest": p.text = c.say("open")
			"garden":
				var i := _placed(target)
				var crop: String = c.s.placed[i].get("crop", "") if i >= 0 else ""
				p.text = c.say("plant" if crop == "" else "harvest" if c.progress(i) >= 1.0 else "growing")
				if crop != "": p["pic"] = crop
				if crop != "" and c.progress(i) < 1.0: p.key = ""
			_:
				p.key = "x"
				p.text = c.say("lift")
		if t.get("built", false) and p.key != "x" and c.can_lift(_placed(target)) == "": p["also"] = {"key": "x", "text": c.say("lift")}
	v.prompt = p


func _say_talk() -> void:
	var who: String = PEOPLE[talk.id]
	talk.bump = maxf(0.0, talk.bump - 0.02)
	var b := {"at": world.over(talk.id), "who": talk.id, "name": c.person(who).name, "flower": c.friend(who).petals, "bump": talk.bump, "text": talk.line, "acts": []}
	match talk.step:
		"line": b.acts = [{"key": "a", "text": c.say("go_on")}]
		"wish":
			var w: Dictionary = c.wish(who)
			b.text = w.get("text", talk.line)
			b["need"] = w.get("need", {}).keys().map(func(k): return {"pic": k, "have": c.have(k), "need": int(w.need[k])})
			b["gives"] = w.get("give", {}).keys().map(func(k): return {"pic": k, "n": int(w.give[k])})
			if c.can_grant(who): b.acts = [{"key": "a", "text": c.say("give")}, {"key": "b", "text": c.say("later")}]
			else: b.acts = [{"key": "a", "text": c.say("close")}]
		"thanks":
			b.text = c.say("thanks2" if talk.get("friend", false) else "thanks")
			b.acts = [{"key": "a", "text": c.say("go_on")}]
	hud.v.bubble = b


const GIVES := {"wood": ["branch", "tree"], "stone": ["pebble", "boulder"], "herbs": ["herb"], "berries": ["bush"]}

func _say_rings() -> void:
	# rings under what the goal needs, and one arrow over the nearest of them
	hud.v.arrow = null
	if mode != "play" or win.is_open() or fade.p > 0.0:
		world.rings([])
		return
	var want: Dictionary = c.wanted()
	var list := []
	for key in world.yard.things:
		var t: Dictionary = world.yard.things[key]
		var on: bool = want.has(t.kind) if t.kind in ["bench", "tent", "leina", "bronkings", "garden"] else false
		for item in GIVES:
			if want.has(item) and t.kind in GIVES[item] and _there(key) and c.can_work(t.kind) == "": on = true
		if on: list.append({"key": key, "at": t.at, "r": {"tree": 0.62, "boulder": 0.72, "bush": 0.52, "bench": 0.80, "tent": 0.95, "garden": 0.70, "leina": 0.45, "bronkings": 0.48, "pebble": 0.27, "herb": 0.30}.get(t.kind, 0.34), "d": world.yard.gap(key, pos)})
	list.sort_custom(func(a, b): return a.d < b.d)
	world.rings(list.slice(0, 7))
	wanted = {}
	for e in list: wanted[e.key] = true
	if list.size() and list[0].key != target and talk.is_empty() and walked >= 0.6: hud.v.arrow = world.over(list[0].key)


func _hour() -> void:
	# the light of this hour, also while something is being built
	var warm := 0.0
	var dark := 0.0
	var t: float = c.s.time
	if t > c.data.night_from - 45.0: warm = clampf((t - c.data.night_from + 45.0) / 40.0, 0.0, 1.0)
	if t > c.data.night_from - 6.0: dark = clampf((t - c.data.night_from + 6.0) / 14.0, 0.0, 1.0)
	world.set_hour(warm, dark)
	for i in c.beds(): world.bed(c.s.placed[i].key, c.s.placed[i].get("crop", ""), c.progress(i))
