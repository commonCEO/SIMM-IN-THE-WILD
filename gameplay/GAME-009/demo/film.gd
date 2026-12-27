extends Node
## Takes the pictures of the README. Each one is set up from the rules, then the clock runs to the moment and stops.
##   demo/film.sh <folder> [names, comma separated] [width x height]
const Main := preload("res://demo/main.tscn")
const JOBS := ["entrance", "way", "sleep", "slam", "spin", "line", "drops", "strike", "hurt", "tired", "half", "again", "won", "gift", "friend", "pause"]

var m
var out := "user://"
var names: Array = JOBS


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
		if a.begins_with("--jobs="): names = Array(a.trim_prefix("--jobs=").split(","))
	m = Main.instantiate()
	add_child(m)
	m.auto = false
	m.sounds.on = false
	m.pad_on = true
	for n in names: await _take(n)
	get_tree().quit()


func _run(seconds: float) -> void:
	for i in roundi(seconds * 60.0): m.tick(1.0 / 60.0)


func _hall(x: float, y: float, stage := 0, step := 0, hearts := 5) -> void:
	m.new_start(true)
	m.w.state.player.x = x * 32.0
	m.w.state.player.y = y * 32.0
	m.w.state.health = hearts
	m.w.boss.stage = stage
	m.w.boss.step = step
	m.w.boss.hp = 60.0 if stage == 0 else 30.0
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
			m.w.state.player.y = m.Region.VOLCANO.y + 30.0
			_run(0.1)
			m._interact()
			_run(1.2)
		"sleep":
			m.new_start(true)
			m.w.state.player.y = 17.6 * 32.0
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
		"strike":
			_hall(54.4, 14.6)
			_run(1.0)
			m.w.state.player.x -= 62.0
			m.w.state.player.y += 14.0
			_until("strike")
			_run(0.12)
		"hurt":
			_hall(54.4, 14.6, 0, 0, 4)
			_until("strike")
			_run(0.5)
		"tired":
			_hall(55.6, 14.0, 0, 1)
			m.w.invulnerable = 9.0
			_until("tired")
			m.w.invulnerable = 0.0
			m.w.boss.hp = 41.0
			_run(1.4)
			_press(JOY_BUTTON_X)
			_run(0.08)
		"half":
			_hall(56.5, 14.4)
			m.w.boss.mode = "tired"
			m.w.boss.d = 4.0
			m.w.boss.hp = 31.0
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
			m.Boss._answer(m.w, "lavatron", m.w.boss_defs.lavatron, m.w.boss, m.Rules.knock(m.w.boss, m.w.boss_defs.lavatron, 3)[-1], [])
			_run(5.6)
		"friend":
			await _take_quiet("gift")
			m._interact()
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
