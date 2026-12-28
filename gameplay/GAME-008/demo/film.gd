extends Node
# Pictures of the game while the scripted player plays it. The time between two pictures is played without drawing.
# User args: --view=night,garden --out=folder     moments set up by hand, see views() below; no player
#            --at=seconds:file.png,seconds:file.png  --keys (keyboard pictures)  --lang=en  --film=folder --from= --to= --fps=
#            --do=seconds:button,seconds:button     extra presses at a given time, e.g. 30:view
#            --bag=wood:9,stone:4  --time=290       what is in the bag and how late it is at the start
#            --size=2                               the size of the signs, as in the settings: 0, 1 or 2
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
var list := []                           # views still to draw
var out := "."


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
			"size":
				m.c.options.size = int(kv[1])
				m.win.did.emit("option", "size")
			"film": film = kv[1]
			"from": span[0] = float(kv[1])
			"to": span[1] = float(kv[1])
			"fps": span[2] = float(kv[1])
			"view": list = Array(kv[1].split(","))
			"out": out = kv[1]
	m.pad = not keyboard
	m.win.ui.pad = m.pad
	m.win.rebuild()


# ---------------------------------------------------------------- moments set up by hand
func stand(id: String, at: Vector2, turn := 0, crop := "", p := 0.0) -> String:
	if not m.world.yard.fits(id, at, turn, m._there): print("the game would not let %s stand at %s" % [id, at])
	m._n += 1
	var d := {"id": id, "at": at, "turn": turn, "day": m.c.s.day, "paid": m.c.cost(id), "key": "built_%d" % m._n}
	if id == "chest": d["items"] = {}
	if crop != "":
		d["crop"] = crop
		d["planted"] = m.c.s.age - p * float(m.c.data.crops[crop].seconds)
	m.c.s.placed.append(d)
	m.world.add_piece(d.key, id, at, turn)
	return d.key


func simm(at: Vector2, to: Vector2) -> void:
	m.pos = at
	m.world.people.simm.face(to - at)


func friend_nups(at: Vector2) -> void:
	m.c.s.nups = {"come": true, "friend": true, "pets": 1, "day": 1}
	m.world.nups.at = at
	m.world.nups.visible = true


func tools(list_: Array, now: String) -> void:
	for id in list_:
		if not m.c.s.tools.has(id): m.c.s.tools.append(id)
	for i in m.c.data.tools.size():
		if m.c.data.tools[i].id == now: m.c.s.tool = i


func later() -> void:
	# some days in: the first goals are reached
	for g in ["pickaxe", "fire", "rest", "torch", "garden", "leina", "slept", "plant"]: m.c.s.done[g] = true
	tools(["pickaxe", "torch"], "axe")
	for k in ["wood", "stone", "herbs", "fiber", "berries", "carrot"]: m.c.s.seen[k] = true
	m.c.s.helped["ranger"] = true
	m.c.s.level = 4
	m.c.s.xp = 60
	m.c.s.day = 4
	m.last_day = 4
	for id in ["ranger", "miner"]: m.c._friend(id).met = 1


func views(id: String) -> void:
	if m.win.is_open(): m.win.close()
	m.cards.clear()
	m.fade = {"p": 0.0, "to": 0.0, "then": Callable()}
	if m.mode == "build": m._leave_build()
	m._close_talk()
	m._again()
	m.walked = 1.0
	m.pad = not keyboard
	match id:
		"dusk":
			stand("fire", Vector2(0.25, -0.75))
			friend_nups(Vector2(0.75, -0.25))
			simm(Vector2(-0.25, -0.25), Vector2(0.25, -0.75))
			m.c.s.time = 291.0
			m.last_sky = "day"
		"night":
			later()
			stand("fire", Vector2(-0.75, -0.5))
			tools([], "torch")
			friend_nups(Vector2(0.9, 0.55))
			simm(Vector2(0.75, 0.1), Vector2(1.4, 0.8))
			m.c.s.time = 322.0
			m.last_sky = "night"
		"moss", "moss_melt", "moss_hearts":
			# the night as the rules make it, a few seconds after nightfall
			later()
			if id == "moss_melt": stand("fire", Vector2(0.25, -0.5))
			simm(Vector2(0.1, -0.2), Vector2(0.4, 0.8))
			m.c.s.time = 322.0
			m.last_sky = "night"
			m.night.clear()
			m.night.came = m.c.s.day
			for i in 4:
				m.night.list.append({"n": i, "at": [Vector2(-0.95, 0.5), Vector2(-0.3, 0.75), Vector2(0.55, 0.5), Vector2(1.5, 0.35)][i], "hits": 0, "state": "walk", "melt": 0.0, "t": 0.0, "look": Vector2(0.1, 0.6), "moving": 0.0, "poof": false})
				var q = m.world._moss[i]
				q.want = [0.5, 0.2, -0.3, -0.7][i]
				q.yaw = q.want
			if id == "moss_melt":
				for i in 4:
					m.night.list[i].state = "oh"
					m.night.list[i].melt = [-0.60, -0.36, -0.18, 0.02][i]      # the steps below add 0.67
			if id == "moss_hearts":
				m.night.list[2].at = Vector2(0.35, 0.15)
				m.step(0.05)
		"blocked":
			m.c.add("wood", 5)
			m.c.add("stone", 4)
			simm(Vector2(0.3, -1.6), Vector2(1.1, -2.1))
			m._begin_build("fire", false)
			simm(Vector2(0.3, -1.6), Vector2(1.1, -2.1))          # turned back to the bench: no room
		"lifted":
			stand("fire", Vector2(0.25, -0.25))
			simm(Vector2(0.95, -0.25), Vector2(0.25, -0.25))
			m._lift(m.c.s.placed[0].key)
		"pet":
			later()
			friend_nups(Vector2(0.55, -0.35))
			simm(Vector2(0.0, -0.35), Vector2(0.55, -0.35))
			m.step(0.02)
			m._hello()
		"wish":
			later()
			simm(Vector2(2.35, -0.05), Vector2(2.89, -0.97))
			m._talk("bronkings")
			m.talk.shown = 1.0
			m._talk_on()
		"garden":
			later()
			stand("garden", Vector2(-0.5, -0.75), 0, "carrot", 1.0)
			stand("garden", Vector2(0.75, -0.75), 0, "berries", 1.0)
			stand("garden", Vector2(-0.5, 0.0), 0, "herbs", 0.7)
			stand("garden", Vector2(0.75, 0.0), 0, "magicFlower", 1.0)
			stand("garden", Vector2(-0.25, 0.75), 0, "potato", 0.15)
			stand("garden", Vector2(0.75, 0.75), 0, "berries", 0.5)
			friend_nups(Vector2(1.5, 0.3))
			simm(Vector2(0.13, -0.45), Vector2(-0.5, -0.75))
		"camp":
			later()
			stand("fire", Vector2(0.0, -1.0))
			stand("chest", Vector2(-0.75, -0.5), 1)
			stand("table", Vector2(1.0, -1.0))
			stand("yardLamp", Vector2(-1.5, -0.25))
			stand("garden", Vector2(-0.25, 0.5), 0, "berries", 0.6)
			stand("garden", Vector2(0.75, 0.5), 0, "carrot", 1.0)
			friend_nups(Vector2(1.95, 0.75))
			simm(Vector2(1.45, 0.45), Vector2(0.75, 0.5))
		"goals", "map", "skills":
			later()
			stand("fire", Vector2(0.25, -0.75))
			stand("garden", Vector2(-0.5, 0.25), 0, "carrot", 0.5)
			friend_nups(Vector2(0.75, -0.25))
			m.c.s.points = 2
			m.c.s.friends.ranger.petals = 2
			m._talk("leina")
			m._close_talk()
			m.c.add("berries", 2)
			m.step(0.02)
			m._open_bag("")
			m.win.use("tab:" + id)
		"bag":
			later()
			for q in [["wood", 14], ["stone", 9], ["herbs", 6], ["fiber", 4], ["berries", 12], ["carrot", 3], ["star", 6]]: m.c.add(q[0], q[1])
			simm(Vector2(0.55, -1.75), Vector2(1.1, -2.1))
			m.step(0.02)
			m._open_bag("")
		"chest":
			later()
			for q in [["wood", 14], ["stone", 9], ["herbs", 6], ["berries", 12], ["carrot", 3], ["star", 6]]: m.c.add(q[0], q[1])
			stand("chest", Vector2(0.25, -0.5))
			m.c.s.placed[0].items = {"wood": 26, "stone": 17, "fiber": 8, "potato": 5}
			simm(Vector2(0.25, 0.15), Vector2(0.25, -0.5))
			m.step(0.02)
			m._use(m.c.s.placed[0].key)
			m.win.move(Vector2.RIGHT)
		"store", "share":
			later()
			stand("chest", Vector2(-0.75, -0.5), 1)
			stand("bed", Vector2(0.25, 0.5), 2)
			friend_nups(Vector2(0.75, -0.35))
			m.c.s.placed[0].items = {"wood": 26, "stone": 17, "fiber": 8, "potato": 5}
			m.c.add("wood", 1)
			simm(Vector2(-0.05, -0.45), Vector2(-0.75, -0.5))
			m.step(0.02)
			if id == "share":
				m._open_bag("home")
				m.win._focus("recipe:chest")
		"full":
			later()
			friend_nups(Vector2(-0.6, 0.35))
			m.c.add("wood", 400)
			var stone: String = m.world.yard.near("stone_c", Vector2(2.6, -0.4))
			simm(m.world.yard.stand(stone, Vector2(0.3, 0.3), m._there), m.world.yard.things[stone].at)
			m.step(0.02)
			m._use(stone)
			for i in 60: m.step(1.0 / 60)
		"oak": simm(Vector2(-3.0, -3.1), Vector2(-2.0, -2.0))
		"front": simm(Vector2(0.2, 1.55), Vector2(0.2, 3.0))
		"title": m._title(true)
		"plant":
			stand("garden", Vector2(-0.5, 0.25))
			simm(Vector2(0.2, 0.25), Vector2(-0.5, 0.25))
			m.step(0.02)
			m._use(m.c.s.placed[0].key)
		"pause", "help", "settings", "new": m.win.show_page(id)
	for i in 40: m.step(1.0 / 60)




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
		if frames > 3: get_viewport().get_texture().get_image().save_jpg("%s/%04d.jpg" % [film, n], 0.96)
		n += 1
		if span[0] + n / span[2] > span[1]: get_tree().quit()
		return
	if list.size():
		if frames == 1: views(list[0])
		if frames < 4: return
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, list[0]])
		list.remove_at(0)
		frames = 0
		return
	if shots.is_empty(): return get_tree().quit()
	if frames == 1: play(shots[0][0])
	if frames == 4:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(shots[0][1])
		print("%.2f %s goal %s target %s" % [robot.t, shots[0][1], robot.goal, m.target])
		shots.remove_at(0)
		frames = 0
