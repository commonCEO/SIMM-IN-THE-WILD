extends Node
# Pictures of the game while the scripted player plays it. The time between two pictures is played without drawing.
# User args: --at=seconds:file.png,seconds:file.png  --keys (keyboard pictures)  --lang=en  --film=folder --from= --to= --fps=
#            --do=seconds:button,seconds:button     extra presses at a given time, e.g. 30:view
#            --bag=wood:9,stone:4  --time=290       what is in the bag and how late it is at the start
var m
var robot
var shots := []
var extra := []
var frames := 0
var keyboard := false
var film := ""
var span := [0.0, 0.0, 12.0]
var n := 0
var idle := false


func _ready() -> void:
	m = load("res://demo/main.tscn").instantiate()
	m.manual = true
	add_child(m)
	robot = load("res://demo/robot.gd").new(m)
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		match kv[0]:
			"at":
				for q in kv[1].split(","): shots.append([float(q.split(":")[0]), q.split(":", true, 1)[1]])
			"do":
				for q in kv[1].split(","): extra.append([float(q.split(":")[0]), q.split(":")[1]])
			"bag":
				for q in kv[1].split(","): m.c.add(q.split(":")[0], int(q.split(":")[1]))
			"time": m.c.s.time = float(kv[1])
			"keys": keyboard = true
			"idle": idle = true
			"lang": m.c.lang = kv[1]
			"film": film = kv[1]
			"from": span[0] = float(kv[1])
			"to": span[1] = float(kv[1])
			"fps": span[2] = float(kv[1])
	if kv_is("lang"): m.win.rebuild()


func kv_is(id: String) -> bool:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + id + "="): return true
	return false


func play(until: float) -> void:
	while robot.t < until - 0.0001:
		if not idle or m.mode == "title": robot.think(1.0 / 60)
		else: robot.t += 1.0 / 60
		while extra.size() and robot.t >= extra[0][0]: robot.press(extra.pop_front()[1])
		m.step(1.0 / 60)
	if keyboard:
		m.pad = false
		m.step(0.0)


func _process(_d: float) -> void:
	frames += 1
	if film != "":
		if frames < 3: return
		play(span[0] + n / span[2])
		await RenderingServer.frame_post_draw
		if frames > 3: get_viewport().get_texture().get_image().save_png("%s/%04d.png" % [film, n])
		n += 1
		if span[0] + n / span[2] > span[1]: get_tree().quit()
		return
	if shots.is_empty(): return get_tree().quit()
	if frames == 1: play(shots[0][0])
	if frames == 4:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(shots[0][1])
		print("%.2f %s goal %s target %s" % [robot.t, shots[0][1], robot.goal, m.target])
		shots.remove_at(0)
		frames = 0
