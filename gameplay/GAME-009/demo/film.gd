extends Node
## Takes the pictures of the README. Each one is set up from the rules, then the clock runs to the moment and stops.
##   demo/film.sh <folder> [names, comma separated] [width x height]
## With --play=<seconds> a test player walks and fights through the whole route, and every third step becomes a picture (20 a second).
## --when=4-9,12-20 keeps only these seconds, --when=0-0 writes only what the boss does and when.
const Main := preload("res://demo/main.tscn")
const Players := preload("res://fixtures/players.gd")
const JOBS := ["entrance", "way", "sleep", "slam", "spin", "line", "drops", "strike", "behind", "hurt", "tired", "half", "again", "won", "gift", "friend", "out", "start", "pause"]

var m
var out := "user://"
var names: Array = JOBS
var play := 0.0
var when: Array = []                    # with --when=4-9,12-20 only these seconds become pictures


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--play="): play = float(a.trim_prefix("--play="))
		if a.begins_with("--when="):
			for x in a.trim_prefix("--when=").split(","): when.append(Array(x.split("-")).map(func(y): return float(y)))
		if a.begins_with("--jobs="): names = Array(a.trim_prefix("--jobs=").split(","))
	m = Main.instantiate()
	add_child(m)
	m.auto = false
	m.sounds.on = false
	m.pad_on = true
	if play > 0.0: await _play()
	else:
		for n in names: await _take(n)
	get_tree().quit()


## A test player whose presses are the events of a controller.
class Hands extends "res://fixtures/players.gd":
	var m
	var step := 0

	func frame(buttons := [], way := Vector2.ZERO, dt := DT) -> Array:
		for a in [[JOY_AXIS_LEFT_X, way.x], [JOY_AXIS_LEFT_Y, way.y]]:
			var e := InputEventJoypadMotion.new()
			e.axis = a[0]
			e.axis_value = a[1]
			m.use(e)
		for b in [[JOY_BUTTON_A, 0], [JOY_BUTTON_X, 2]]:
			var e := InputEventJoypadButton.new()
			e.button_index = b[0]
			e.pressed = b[1] in buttons
			m.use(e)
		m.tick(dt)
		step += 1
		return m.events


func _play() -> void:
	m.new_start(false)
	var h := Hands.new(m.w, "child", 3)
	h.m = m
	var way: Array = m.stage.scene.way.map(func(t): return Vector2(t[0], t[1]) * 32.0) if m.stage.scene.has("way") else [m.Players.mouth(m.id) + Vector2(0, 40), null, Vector2(32, 28.4) * 32, Vector2(50.5, 28.4) * 32, Vector2(56.5, 26) * 32, Vector2(56.5, 19.4) * 32]
	var n := 0
	var still := 0.0
	var was := ""
	while h.step < play * 60.0:
		if way.size():
			if way[0] == null:
				h.frame([0])
				way.pop_front()
			elif h.pos().distance_to(way[0]) < 6.0: way.pop_front()
			else: h.frame([], (way[0] - h.pos()).normalized())
		elif m.w.boss.mode == "won":
			still += 1.0 / 60.0
			var g: Vector2 = m.Rules.gift_at(m.w.boss_defs[m.id], m.w.boss)
			if still > 3.0 and h.pos().distance_to(g) > 38.0: h.frame([], (g - h.pos()).normalized())
			else: h.frame([0] if int(still * 60.0) == 300 or int(still * 60.0) == 480 else [])
			if still > 10.0: break
		else: h._play()
		if m.w.boss.get("mode", "") + m.w.boss.get("attack", "") != was:
			was = m.w.boss.get("mode", "") + m.w.boss.get("attack", "")
			print("%6.2f s  %s" % [h.step / 60.0, was])
		if h.step % 3 == 0 and (when.is_empty() or when.any(func(x): return h.step >= x[0] * 60.0 and h.step < x[1] * 60.0)):
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg(out.path_join("f%05d.jpg" % n), 0.93)
			n += 1
	print("pictures ", n, " ", m.w.boss.get("mode", ""))


func _def() -> Dictionary:
	return m.w.boss_defs[m.id]


func _run(seconds: float) -> void:
	for i in roundi(seconds * 60.0): m.tick(1.0 / 60.0)


func _hall(x: float, y: float, stage := 0, step := 0, hearts := 5) -> void:
	m.new_start(true)
	var room: Rect2 = m.Rules.hall(_def())                  # the places below are those of the last hall of both caves
	m.w.state.player.x = room.position.x + (x - 49.0) * 32.0
	m.w.state.player.y = room.position.y + (y - 8.0) * 32.0
	m.w.state.health = hearts
	m.w.boss.stage = stage
	m.w.boss.step = step
	m.w.boss.hp = _def().health * _def().stages[stage].from
	m.w.boss.mode = "pause"
	m.w.boss.t = 0.0
	m.w.boss.d = 0.4
	_run(0.45)


func _until(mode: String, limit := 8.0) -> void:
	var t := 0.0
	while m.w.boss.mode != mode and t < limit:
		m.tick(1.0 / 60.0)
		t += 1.0 / 60.0


func _take(n: String) -> void:
	match n:
		"entrance":
			m.new_start(false)
			_run(0.6)
		"way":
			m.new_start(false)
			m.w.state.player.y = m.Players.mouth(m.id).y + 30.0
			_run(0.1)
			_press(JOY_BUTTON_A)
			_run(1.2)
		"sleep":
			m.new_start(true)
			if _def().where == "outside":
				m.w.state.player.x = (_def().hall[0] + 2.0) * 32.0
				_run(0.2)
			else: m.w.state.player.y = 17.6 * 32.0
			_run(1.0)
		"slam":
			_hall(54.4, 14.6)
			_run(1.05)
		"spin":
			_hall(57.6, 14.6, 0, 1)
			_run(1.25)
		"line":
			_hall(59.6, 15.4, 1, 0)
			_run(1.0)
		"drops":
			_hall(52.6, 15.0, 1, 1)
			_run(1.72)
		"spring":                                           # the four attacks of Kristallkuningas
			_hall(53.2, 15.0)
			_run(1.3)
		"stomp":
			_hall(57.6, 14.6, 0, 1)
			_run(1.25)
		"fan":
			_hall(54.6, 15.4, 1, 0)
			_run(1.4)
		"rain":
			_hall(53.4, 14.8, 2, 0)
			_run(1.72)
		"roots":                                            # the four attacks of the old tree
			_hall(54.0, 15.2)
			_run(1.4)
		"aside":                                            # Simm exactly to the right and to the left of the boss
			_hall(60.2, 12.9, 0, 1)
			m.w.state.player.y = m.w.boss.y
			_run(1.4)
		"sweep":
			_hall(57.6, 14.6, 0, 1)
			_run(1.4)
		"acorns":
			_hall(53.4, 14.8, 1, 1)
			_run(1.75)
		"vine":
			_hall(60.0, 15.6, 1, 0)
			_run(1.3)
		"vines":
			_hall(60.0, 15.6, 1, 0)
			_run(1.0)
			m.w.state.player.y -= 76.0
			_until("strike")
			_run(0.1)
		"rootsup":
			_hall(54.0, 15.2)
			_run(1.0)
			m.w.state.player.x -= 40.0
			m.w.state.player.y -= 56.0
			_until("strike")
			_run(0.2)
		"path":
			m.new_start(false)
			m.w.state.player.y += 150.0
			_run(1.5)
		"gap":
			m.new_start(true)
			_run(1.2)
		"springs":
			_hall(59.8, 15.0)
			_run(1.0)
			m.w.state.player.y -= 76.0
			_until("strike")
			_run(0.1)
		"rains":
			_hall(53.4, 14.8, 2, 0)
			_run(1.0)
			m.w.state.player.y -= 62.0
			_until("strike")
			_run(0.12)
		"strike":
			_hall(54.4, 14.6)
			_run(1.0)
			m.w.state.player.x -= 62.0
			m.w.state.player.y += 14.0
			_until("strike")
			_run(0.12)
		"behind":                                           # Simm behind Lavatron while a warning runs
			_hall(56.5, 11.1)
			_run(1.0)
		"start":
			m.new_start(true)
			m.w.state.player.x = 24.5 * 32.0
			m.w.state.player.y = 28.0 * 32.0
			_run(1.2)
		"out":
			await _take_quiet("gift")
			_press(JOY_BUTTON_A)
			if _def().where != "outside": m.w.state.player.y = 21.0 * 32.0
			_run(4.5)
		"hurt":
			_hall(54.4, 14.6, 0, 0, 4)
			_until("strike")
			_run(0.5)
		"tired":
			_hall(55.6, 14.0, 0, 1)
			m.w.invulnerable = 9.0
			_until("tired")
			m.w.invulnerable = 0.0
			m.w.boss.hp = _def().health * 0.68
			_run(1.4)
			_press(JOY_BUTTON_X)
			_run(0.08)
		"half":
			_hall(56.5, 14.4)
			m.w.boss.mode = "tired"
			m.w.boss.d = 4.0
			m.w.boss.hp = _def().health * _def().stages[1].from + 1.0
			_run(0.4)
			_press(JOY_BUTTON_X)
			_run(0.7)
		"again":
			_hall(54.4, 14.6, 0, 0, 1)
			_until("strike")
			_run(3.2)
		"won":
			_hall(55.9, 14.5, 1, 0)
			m.w.boss.mode = "tired"
			m.w.boss.d = 4.0
			m.w.boss.hp = 1.0
			_run(0.4)
			_press(JOY_BUTTON_X)
			_run(2.4)
		"gift":
			_hall(55.6, 15.4, 1, 0)
			m.w.boss.mode = "tired"
			m.w.boss.hp = 1.0
			m.w.boss.d = 4.0
			m.Boss._answer(m.w, m.id, m.w.boss_defs[m.id], m.w.boss, m.Rules.knock(m.w.boss, m.w.boss_defs[m.id], 3)[-1], [])
			_run(5.6)
		"friend":
			await _take_quiet("gift")
			_press(JOY_BUTTON_A)
			_run(0.9)
		"pause":
			_hall(55.6, 15.4)
			_press(JOY_BUTTON_START)
			m.pause.at = 1
			m._rows()
	for i in 5:                                             # the signs find their places while they are drawn
		await get_tree().process_frame
		if not m.w.paused: m.tick(1.0 / 60.0)
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path := out.path_join(n + ".png")
	get_viewport().get_texture().get_image().save_png(path)
	print(n, " ", m.w.boss.get("mode", "outside"))


func _take_quiet(n: String) -> void:
	var was := out
	out = "user://"
	await _take(n)
	out = was


func _press(b: int) -> void:
	for down in [true, false]:
		var e := InputEventJoypadButton.new()
		e.button_index = b
		e.pressed = down
		m.use(e)
		m.tick(1.0 / 60.0)
