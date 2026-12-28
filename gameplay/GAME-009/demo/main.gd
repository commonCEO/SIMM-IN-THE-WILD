extends Node3D
## GAME-009 demo: from the entrance of the cave to the present of the boss, with keyboard, mouse or controller.
## The rules are boss_rules.gd, boss_world.gd and the unchanged modules of GAME-006. This file passes the buttons on and says what the
## signs show. Test keys: F5 new start, F6 to the door of the hall, F7 one knock before the end, F9 save and load, F10 encounter off or on.
## --boss=<name in data/bosses.json> after a lone -- on the command line chooses the boss; F8 goes to the next one that has a scene.

const Combat := preload("res://combat_rules.gd")
const Region := preload("res://region_rules.gd")
const Boss := preload("res://boss_world.gd")
const Rules := preload("res://boss_rules.gd")
const Players := preload("res://fixtures/players.gd")
const Stage := preload("res://demo/stage.gd")
const Hud := preload("res://ui/hud.gd")
const Bar := preload("res://ui/boss_bar.gd")
const Pause := preload("res://ui/pause.gd")
const Sounds := preload("res://demo/sounds.gd")

const KEYS := {KEY_SPACE: "Space", KEY_ESCAPE: "Escape", KEY_1: "Digit1", KEY_2: "Digit2", KEY_3: "Digit3", KEY_4: "Digit4", KEY_5: "Digit5",
	KEY_6: "Digit6", KEY_W: "KeyW", KEY_A: "KeyA", KEY_S: "KeyS", KEY_D: "KeyD", KEY_UP: "ArrowUp", KEY_DOWN: "ArrowDown", KEY_LEFT: "ArrowLeft",
	KEY_RIGHT: "ArrowRight", KEY_E: "KeyE"}
const BUTTONS := {JOY_BUTTON_A: 0, JOY_BUTTON_B: 1, JOY_BUTTON_X: 2, JOY_BUTTON_LEFT_SHOULDER: 4, JOY_BUTTON_RIGHT_SHOULDER: 5, JOY_BUTTON_START: 9,
	JOY_BUTTON_DPAD_UP: 12, JOY_BUTTON_DPAD_DOWN: 13, JOY_BUTTON_DPAD_LEFT: 14, JOY_BUTTON_DPAD_RIGHT: 15}
const DPAD := {12: Vector2.UP, 13: Vector2.DOWN, 14: Vector2.LEFT, 15: Vector2.RIGHT}
const TRIGGERS := {JOY_AXIS_TRIGGER_RIGHT: 7}
const STICKS := {JOY_AXIS_LEFT_X: 0, JOY_AXIS_LEFT_Y: 1, JOY_AXIS_RIGHT_X: 2, JOY_AXIS_RIGHT_Y: 3}
const TILE := 32.0
const SEEN_ENOUGH := 2                                                       # so often each warning is explained in words

var id := "lavatron"                     # the boss of this scene
var w: Dictionary
var stage: Stage
var hud: Hud
var bar: Bar
var pause: Pause
var sounds: Sounds
var texts: Dictionary
var lang := "et"
var calm := false
var on := true
var auto := true                         # tests and the film turn the clock themselves
var events: Array = []                   # what happened in the last frame, for tests
var pad_on := false
var _buttons := {}
var _axes := [0.0, 0.0, 0.0, 0.0]
var _now := 0.0
var _told := {}                          # attack -> how often its words were shown
var _word := ""
var _banner_left := 0.0
var _tool_was := -1
var _bag_was := 0
var _fade := 0.0
var _in := false
var _steps := 0.0
var _far := {}                           # tile -> tiles to walk from there to the place the arrow leads to
var _far_to := Vector2i(-1, -1)


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--boss="): id = a.trim_prefix("--boss=")
	texts = JSON.parse_string(FileAccess.get_file_as_string("res://data/text.json"))
	stage = Stage.new()
	add_child(stage)
	var layer := CanvasLayer.new()
	add_child(layer)
	bar = Bar.new()
	layer.add_child(bar)
	hud = Hud.new()
	layer.add_child(hud)
	bar.hud = hud
	pause = Pause.new()
	layer.add_child(pause)
	pause.chosen.connect(_menu)
	sounds = Sounds.new()
	add_child(sounds)
	stage.simm.landed.connect(func(): sounds.play("step"))
	pad_on = Input.get_connected_joypads().size() > 0
	Input.joy_connection_changed.connect(func(_d, c): pad_on = c; _buttons.clear(); _axes = [0.0, 0.0, 0.0, 0.0])
	new_start(false)


## A text. What is said about one boss has its name in front: "lavatron/wakes".
func say(what: String) -> String:
	for t in [id + "/" + what, what]:
		if texts.has(t): return texts[t][lang]
	return what


func new_start(at_door: bool) -> void:
	w = Players.at_door(["hand", "axe", "pickaxe", "bow", "torch"], false, id) if at_door else Players.world(["hand", "axe", "pickaxe", "bow", "torch"], false, id)
	pause.visible = false
	w.state.crystalFound = true                             # the crystal of 0.6 lies in the middle of both halls until it is taken once
	stage.set_scene(id)
	_far_to = Vector2i(-1, -1)
	Boss.enable(w, Players.defs(), on, {"calm": calm})
	w.log.clear()
	w.input_mode = "pad"
	_told = {}
	_bag_was = 0
	hud.v.banner = null
	hud.v.rows = []
	_in = w.state.inCave
	stage.show_world(w, 0.0, true)
	_signs(0.0)


func _process(dt: float) -> void:
	if auto: tick(minf(dt, 0.05))


# ------------------------------------------------------------------------------------------------ buttons

func _unhandled_input(ev: InputEvent) -> void:
	if use(ev): get_viewport().set_input_as_handled()


func use(ev: InputEvent) -> bool:
	if ev is InputEventKey:
		var code: int = ev.physical_keycode if ev.physical_keycode != KEY_NONE else ev.keycode
		if ev.pressed and not ev.echo and code >= KEY_F5 and code <= KEY_F10:
			_test_key(code)
			return true
		if ev.pressed: pad_on = false
		if w.paused and ev.pressed:
			match code:
				KEY_UP, KEY_W: pause.move(-1)
				KEY_DOWN, KEY_S: pause.move(1)
				KEY_ENTER, KEY_E, KEY_SPACE: pause.press()
				KEY_ESCAPE: _menu("go_on")
			return true
		if not KEYS.has(code): return false
		if ev.pressed: Boss.key_down(w, KEYS[code], ev.echo)
		else: Combat.key_up(w, KEYS[code])
		return true
	if ev is InputEventJoypadButton and BUTTONS.has(ev.button_index):
		pad_on = true
		var b: int = BUTTONS[ev.button_index]
		if w.paused:
			if ev.pressed:
				match b:
					12: pause.move(-1)
					13: pause.move(1)
					0: pause.press()
					1, 9: _menu("go_on")
			_buttons[b] = false
			return true
		_buttons[b] = ev.pressed
		return true
	if ev is InputEventJoypadMotion:
		if TRIGGERS.has(ev.axis): _buttons[TRIGGERS[ev.axis]] = ev.axis_value > 0.5
		elif STICKS.has(ev.axis): _axes[STICKS[ev.axis]] = ev.axis_value
		if absf(ev.axis_value) > 0.3: pad_on = true
		return true
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT and not w.paused:
		if ev.pressed:
			pad_on = false
			for i in 6:
				if hud.touch("tool%d" % i).has_point(ev.position):
					Combat.select_tool(w, i)
					return true
			var way: Vector2 = stage.floor_at(ev.position) - Vector2(w.state.player.x, w.state.player.y)
			if way.length() > 1.0: w.aim = {"x": way.normalized().x, "y": way.normalized().y}
			Combat.begin_action(w)
		else: Combat.end_action(w)
		return true
	return false


func _test_key(code: int) -> void:
	match code:
		KEY_F5: new_start(false)
		KEY_F6: new_start(true)
		KEY_F7:
			if not w.boss.is_empty() and not w.boss.mode in Rules.DONE: w.boss.hp = 1.0
		KEY_F8:
			var all := stage.scenes.keys().filter(func(b): return w.boss_defs.has(b) or Players.defs().has(b))
			id = all[(all.find(id) + 1) % all.size()]
			new_start(false)
		KEY_F9:
			Combat.save(w)
			Combat.reload_page(w)
			w.started = true
			w.paused = false
			w.keys = {}
			Boss.enable(w, Players.defs(), on, {"calm": calm})
			pause.visible = false
			stage.show_world(w, 0.0, true)
		KEY_F10:
			on = not on
			Boss.enable(w, Players.defs(), on, {"calm": calm})


func _menu(row: String) -> void:
	match row:
		"go_on":
			Combat.close_modal(w)
			pause.visible = false
			_buttons.clear()
			w.pad_previous = {0: true, 1: true, 2: true, 9: true}      # the press that closed the sheet does nothing in the game
			return
		"calm":
			calm = not calm
			w.boss_options = {"calm": calm}
		"language": lang = "en" if lang == "et" else "et"
		"sound": sounds.on = not sounds.on
	_rows()


func _rows() -> void:
	pause.title = say("pause")
	pause.pad = pad_on
	pause.rows = [{"id": "go_on", "text": say("go_on")}, {"id": "calm", "text": say("calm"), "sub": say("calm_sub"), "value": say("on" if calm else "off")},
		{"id": "language", "text": say("language"), "value": say("language_is")}, {"id": "sound", "text": say("sound"), "value": say("on" if sounds.on else "off")}]
	pause.queue_redraw()


# ------------------------------------------------------------------------------------------------ one frame

func tick(dt: float) -> void:
	_now += dt * 1000.0
	var held := []
	var go := Vector2.ZERO                                  # the D-pad walks like the left stick
	for b in _buttons:
		if not _buttons[b]: continue
		if DPAD.has(b) and not w.paused: go += DPAD[b]
		else: held.append(b)
	var axes := _axes.duplicate()
	if go != Vector2.ZERO:
		axes[0] = go.normalized().x
		axes[1] = go.normalized().y
	var was_swing: float = w.state.player.get("swing", 0.0)
	var was_door: bool = w.state.inCave
	var had := float(w.state.health)
	var was := Vector2(w.state.player.x, w.state.player.y)
	var well: bool = w.death == null
	events = Boss.frame(w, dt, {"buttons": held, "axes": axes} if pad_on else null, _now)
	w.state.time = minf(w.state.time, 120.0)               # the demo stays in the day of the entrance, night belongs to other modules
	if not w.state.inCave: _fence(was)
	w.log.clear()
	if w.state.player.get("swing", 0.0) > was_swing: _swung()
	if w.paused and not pause.visible:
		_rows()
		pause.open()
	if was_door != w.state.inCave:
		_fade = 1.0
		sounds.play("open")
		if w.state.inCave: _row("sun", say("cave"))
	for e in events: _event(e)
	if well and w.death != null:                            # 0.6 itself: the last heart outside the hall
		_banner("heart", say("camp"), say("camp_sub"), 5.0)
		sounds.play("lift")
	elif w.state.health < had and not events.any(func(e): return e.type in ["hurt", "fall"]):
		sounds.play("ouch")
		_row("roast" if w.state.hunger <= 0.0 else "heart", say("hungry" if w.state.hunger <= 0.0 else "bite"), false, true)
	if not w.paused:
		stage.hold(Combat.tool_id(w))
		stage.show_world(w, dt)
	_signs(dt)


## True where the boss lives: in its cave, or anywhere in the scene when it lives in the open.
func _there() -> bool:
	return w.state.inCave or stage.scene.get("outside", false)


## The trees and bushes of a place in the open.
func _free(x: float, y: float) -> bool:
	for r in stage.scene.free:
		if Rect2(r[0], r[1], r[2], r[3]).grow(0.01).has_point(Vector2(x, y) / TILE): return true
	return false


## The demo has only a small piece of ground before the cave, and in the open a way between bushes.
func _fence(was: Vector2) -> void:
	var p: Dictionary = w.state.player
	if _there():
		if _free(p.x, p.y): return
		if _free(p.x, was.y): p.y = was.y
		elif _free(was.x, p.y): p.x = was.x
		else:
			p.x = was.x
			p.y = was.y
		return
	var m := Players.mouth(id)
	p.x = clampf(p.x, m.x - 215.0, m.x + 215.0)
	p.y = clampf(p.y, m.y + 10.0, m.y + 190.0)


## A or E beside the boss: the present or a friendly word.
func _used(what: String) -> void:
	match what:
		"gift":
			var d: Dictionary = w.boss_defs[w.boss_id]
			for thing in d.gift.items:
				_row(thing, "%s +%d" % [say(thing), d.gift.items[thing]], true)
				for i in int(d.gift.items[thing]):
					hud.v.flying.append({"pic": thing, "from": stage.screen(stage._gift.position + Vector3(0, 0.8, 0)), "p": -0.15 * hud.v.flying.size()})
			stage.boss.gives()
			_banner("star", say("got"), "")
			sounds.play("star")
		"full":
			_row("bag", say("full"), false, true)
			sounds.play("no")
		"greet":
			stage.boss.knocked()
			for i in 3: hud.v.sparks.append({"at": stage.screen(stage.boss.top()), "p": -0.12 * i, "kind": "heart", "dx": -40.0 + 40.0 * i})
			sounds.play("purr")


func _swung() -> void:
	var p := Vector2(w.state.player.x, w.state.player.y)
	var way := Vector2(w.aim.x, w.aim.y)
	if not w.boss.is_empty() and p.distance_to(Vector2(w.boss.x, w.boss.y)) < 90.0: way = Vector2(w.boss.x, w.boss.y) - p
	stage.swing(way)
	sounds.play("swing")


func _event(e: Dictionary) -> void:
	match e.type:
		"wake":
			_banner("", say("wakes"), say("wakes_sub"), 2.6)
			sounds.play("wake")
		"warn":
			_told[e.attack] = _told.get(e.attack, 0) + 1
			_word = say("warn_" + e.attack) if _told[e.attack] <= SEEN_ENOUGH else ""
			sounds.play("warn")
		"strike":
			stage.strike(w.boss)
			sounds.play("strike")
			_word = ""
		"hurt": sounds.play("ouch")
		"knock":
			stage.knock(Vector2(w.state.player.x - w.boss.x, w.state.player.y - w.boss.y))
			sounds.play("mine")
		"stage":
			_banner("star", say("half"), say("half_sub"), 2.6)
			sounds.play("good")
		"won":
			_banner("star", say("won"), say("won_sub"))
			sounds.play("level")
		"calm": _row("heart", say("sleeps"))
		"gift", "full", "greet": _used(e.type)
		"again":                                            # the warnings grow three times; from then on the calm fight is named
			_banner("heart", say("again"), say("again_calm" if w.boss.tries > 3 and not calm else "again_sub"), 4.6)
			_told = {}
			sounds.play("lift")


func _banner(pic: String, title: String, sub: String, seconds := 3.6) -> void:
	hud.v.banner = {"title": title, "sub": sub, "a": 0.0}
	if _there(): hud.v.banner.top = 20.0             # in the place of the bar, above the heads
	if pic == "": hud.v.banner.sign = "news"
	else: hud.v.banner.pic = pic
	_banner_left = seconds


func _row(pic: String, text: String, fresh := false, bad := false) -> void:
	hud.v.rows.append({"pic": pic, "text": text, "a": 1.0, "new": fresh, "bad": bad, "left": 4.0})


# ------------------------------------------------------------------------------------------------ signs

func _signs(dt: float) -> void:
	var st: Dictionary = w.state
	var v: Dictionary = hud.v
	var f: Dictionary = w.get("boss", {})
	v.pad = pad_on
	v.numbers = true
	v.level = int(st.level)
	v.xp = clampf(float(st.xp) / (float(st.level) * 35.0), 0.0, 0.99)
	v.hearts = float(st.health)
	if w.get("boss_rest", null) != null and not w.boss_rest.moved: v.hearts = 0.0      # filled again in the dark
	v.max_hearts = Combat.max_health(st)
	v.food = float(st.hunger)
	v.food_show = move_toward(v.food_show, 1.0 if st.hunger < 40.0 else 0.0, dt * 3.0)
	v.tools = Combat.TOOLS.map(func(t): return {"pic": "bow_arrow" if t == "bow" else t, "have": st.tools.has(t)})
	v.tool = int(w.tool)
	if _tool_was != int(w.tool):
		if _tool_was >= 0: v.tool_show = 1.8
		_tool_was = int(w.tool)
	v.tool_show = maxf(0.0, v.tool_show - dt)
	v.tool_name = say({"rod": "rod_name"}.get(Combat.tool_id(w), Combat.tool_id(w)))
	var used := Combat.used_slots(st)
	var bump: float = v.bag.bump if v.bag != null else 0.0
	if used > _bag_was: bump = 1.0
	_bag_was = used
	v.bag = {"used": used, "slots": int(st.bagSlots), "bump": maxf(0.0, bump - dt * 3.0), "new": false}
	# fading: through a door, and the short rest after the last heart
	_fade = move_toward(_fade, 0.0, dt * 2.6)
	var rest = w.get("boss_rest", null)
	v.fade = _fade
	if rest != null: v.fade = clampf(rest.t / 0.45, 0.0, 1.0) if not rest.moved else clampf((Boss.REST - rest.t) / 0.5, 0.0, 1.0)
	# goal
	var rec := Boss.record(w, id)
	var trial := {"inventory": st.inventory.duplicate(true), "bagSlots": st.get("bagSlots", 20)}
	var full := not Rules.take(rec.duplicate(true), Players.defs()[id] if w.boss_defs.is_empty() else w.boss_defs[id],
		func(thing: String, n: int) -> bool: return Combat.add_item(trial, thing, n))
	var goal := "goal_enter" if not _there() else "goal_find"
	if rec.gift == "taken": goal = "goal_done"
	elif rec.gift == "waiting": goal = "goal_room" if full else "goal_gift"
	elif not f.is_empty() and _there() and (rec.tries > 0 or rec.left < 1.0 or f.mode != "sleep" or Boss._facing(w)): goal = "goal_cool"
	v.goal = {"pic": {"goal_enter": "torch", "goal_find": "torch", "goal_gift": "star", "goal_done": "heart", "goal_room": "bag"}.get(goal, "axe"), "text": say(goal), "need": [],
		"done": 1.0 if goal == "goal_done" else 0.0}
	if not on and _there(): v.goal = null
	# banner, rows, flying things
	if v.banner != null:
		_banner_left -= dt
		v.banner.a = move_toward(v.banner.a, 1.0 if _banner_left > 0.0 else 0.0, dt * 4.0)
		if _banner_left <= 0.0 and v.banner.a <= 0.0: v.banner = null
	for r in v.rows:
		r.left -= dt
		r.a = clampf(r.left * 2.0, 0.0, 1.0)
	v.rows = v.rows.filter(func(r): return r.left > 0.0)
	for q in v.flying: q.p += dt * 1.1
	v.flying = v.flying.filter(func(q): return q.p < 1.0)
	for q in v.sparks: q.p += dt * 0.7
	v.sparks = v.sparks.filter(func(q): return q.p < 1.0)
	# heads, so that no sign hides a face
	var k := hud.u()
	var a := stage.screen(stage.simm.position + Vector3(0, 1.35, 0))
	v.heads = {"simm": Rect2(a - Vector2(40, 10) * k, Vector2(80, 90) * k)}
	if not f.is_empty():
		var b := stage.screen(stage.boss.head())
		v.heads.boss = Rect2(b - Vector2(75, 75) * k, Vector2(150, 150) * k)
		if bar.rect.has_area(): v.heads.bar = bar.rect.merge(bar.words) if bar.words.has_area() else bar.rect
	_prompt(v, f)
	_arrow(v, f)
	var d: Dictionary = w.boss_defs[w.boss_id] if not f.is_empty() else {}
	bar.v.on = not f.is_empty() and not f.mode in Rules.DONE and _there() and (f.mode != "sleep" or Rules.in_hall(d, st.player.x, st.player.y)) and rest == null
	if not f.is_empty():
		bar.v.name = d.name[lang]
		bar.v.hp = f.hp
		bar.v.max = f.max
		bar.v.tired = f.mode == "tired"
		bar.v.marks = d.stages.slice(1).map(func(s): return s.from)
		bar.v.words = _word if f.mode == "warn" else ""
	bar.quiet = v.banner != null                            # a banner hangs in the same place, one sign at a time
	hud.queue_redraw()


func _prompt(v: Dictionary, f: Dictionary) -> void:
	v.prompt = null
	if w.paused or w.get("boss_rest", null) != null: return
	var t := Boss.target(w)
	if not t.is_empty():
		v.prompt = {"at": stage.screen(Stage.at(t.x, t.y, 1.2)), "key": "a", "text": say(t.kind), "who": "boss" if t.kind == "friend" else "gift"}
		if t.kind == "gift":                                # beside the chest and its star, not over them
			var q := hud.u()
			v.heads.gift = Rect2(stage.screen(Stage.at(t.x, t.y, 1.25)) - Vector2(45, 0) * q, Vector2(90, 175) * q)
		return
	if not f.is_empty() and f.mode == "warn": return        # the words of a warning hang under the bar: nothing covers the marks
	if not f.is_empty() and f.mode == "tired":
		if Combat.tool_id(w) == "rod": v.prompt = {"at": v.heads.simm.position, "key": "", "text": say("rod"), "who": "simm"}
		else: v.prompt = {"at": stage.screen(stage.boss.global_position + Vector3(0, 1.70, 0)), "key": "x", "text": say("now"), "who": "thing"}
		return
	var r := Region.get_target(w)
	if r.get("kind", "") in ["volcano", "cave", "exit"]:
		v.prompt = {"at": stage.screen(Stage.at(r.x, r.y, 1.3 if r.kind == "exit" else 2.0)), "key": "a", "text": say("leave" if r.kind == "exit" else "enter"), "who": "thing"}


## The bouncing arrow. In the cave it shows the next corner of the shortest way: to the boss, then to the present, then out.
func _arrow(v: Dictionary, f: Dictionary) -> void:
	v.arrow = null
	if w.paused or not on or v.prompt != null or w.get("boss_rest", null) != null: return
	var rec := Boss.record(w, id)
	var p := Vector2(w.state.player.x, w.state.player.y)
	var to: Vector2
	var up := 1.3
	if not _there():
		if rec.gift == "taken": return
		to = Players.mouth(id)
		up = 2.0
	elif f.is_empty(): return
	elif rec.gift == "taken" and not w.state.inCave: return
	elif rec.gift == "taken": to = Vector2(Region.DUNGEON_SPAWN.x, Region.DUNGEON_SPAWN.y)
	elif f.mode == "won": to = Rules.gift_at(w.boss_defs[id], f)
	elif f.mode == "sleep" and not bar.v.on: to = Vector2(f.x, f.y)
	else: return
	if _there():
		var q := _next(p, to)
		if q != to: up = 0.3
		to = q
	var k := hud.u()
	v.arrow = stage.screen(Stage.at(to.x, to.y, up)).clamp(Vector2(120, 330) * k, hud.size - Vector2(120, 260) * k)


## The farthest place on the shortest way to `to` that Simm can walk to in a straight line and that is in the window. `to` itself when it is near.
func _next(p: Vector2, to: Vector2) -> Vector2:
	var goal := Vector2i((to / TILE).floor())
	if goal != _far_to: _measure(goal)
	var c := Vector2i((p / TILE).floor())
	var best := p
	for i in 14:
		if c == goal: return to
		var least: float = _far.get(c, INF)
		var n := c
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if _far.get(c + d, INF) < least:
				least = _far[c + d]
				n = c + d
		if n == c: break
		c = n
		var q := (Vector2(c) + Vector2(0.5, 0.5)) * TILE
		if absf(q.x - p.x) > 5.5 * TILE or absf(q.y - p.y) > 3.6 * TILE or (i > 0 and not _straight(p, q)): break
		best = q
	return best


## With a little air on both sides, so that Simm does not catch on a corner.
func _straight(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / 6.0)
	var side := (b - a).normalized().orthogonal() * 8.0
	for i in range(1, n + 1):
		for o: Vector2 in [Vector2.ZERO, side, -side]:
			var q := a.lerp(b, float(i) / n) + o
			if _shut(q): return false
	return true


func _shut(q: Vector2) -> bool:
	return Combat.blocked(w, q.x, q.y) or (not w.state.inCave and not _free(q.x, q.y))


## How far it is from every tile of the place to `goal`.
func _measure(goal: Vector2i) -> void:
	_far_to = goal
	_far = {goal: 0}
	var list := [goal]
	var i := 0
	while i < list.size():
		var c: Vector2i = list[i]
		i += 1
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + d
			if _far.has(n) or n.x < 0 or n.y < 0 or n.x > 90 or n.y > 90: continue
			if _shut((Vector2(n) + Vector2(0.5, 0.5)) * TILE): continue
			_far[n] = _far[c] + 1
			list.append(n)
