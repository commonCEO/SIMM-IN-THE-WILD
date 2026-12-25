extends Node
# Draws one page over a picture, without the 3D camp: for looking at the interface and for the evidence pictures.
# User args: --page=bag --state=start|ready|rich|night --focus=id --filter=now --lang=et|en --pad --back=picture.jpg --shot=file.png
var opt := {"page": "bag", "state": "ready", "focus": "", "filter": "", "lang": "et", "back": "", "shot": "", "press": ""}
var frames := 0
var pad := false


static func fill(c, state: String) -> void:
	match state:
		"start": pass
		"herb":
			for e in [["wood", 3], ["stone", 3], ["herbs", 1]]: c.add(e[0], e[1])
		"some":
			for e in [["wood", 2], ["stone", 3], ["herbs", 1]]: c.add(e[0], e[1])
		"ready", "rich", "night":
			for e in [["wood", 14], ["stone", 9], ["herbs", 5], ["berries", 6], ["fiber", 3]]: c.add(e[0], e[1])
			c.s.tools.append("pickaxe")
			c.s.done["pickaxe"] = true
			c.s.food = 62.0
			c.s.level = 3
			c.s.points = 1
			c.s.skills["gather"] = 1
			if state == "rich":
				for e in [["carrot", 3], ["iron", 2], ["copper", 4], ["crystal", 1], ["meat", 3], ["water", 2], ["potato", 2], ["glass", 2], ["sand", 7], ["fur", 1]]: c.add(e[0], e[1])
				c.s.done["fire"] = true
			if state == "night": c.s.time = 310.0
	c.s.new = {} if state != "herb" else c.s.new


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		if kv.size() == 2: opt[kv[0]] = kv[1]
		if a == "--pad": pad = true
	var c = preload("res://camp.gd").new()
	c.lang = opt.lang
	fill(c, opt.state)
	if opt.back != "":
		var tr := TextureRect.new()
		tr.texture = ImageTexture.create_from_image(Image.load_from_file(opt.back))
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		add_child(tr)
	var w = preload("res://ui/window.gd").new()
	w.c = c
	w.ui.pad = pad
	w.ui.places = ["bench"]
	w.ui.marks = [{"at": Vector2(0.48, 0.60), "pic": "face_simm", "you": true}, {"at": Vector2(0.38, 0.22), "pic": "face_leina"}, {"at": Vector2(0.74, 0.44), "pic": "face_bronkings"}, {"at": Vector2(0.60, 0.33), "pic": "table", "goal": true}, {"at": Vector2(0.24, 0.46), "pic": "bed"}]
	add_child(w)
	if opt.page == "card": w.open_card({"pic": "pickaxe", "title": c.say("c_pickaxe"), "sub": c.say("c_pickaxe2")})
	elif opt.page == "morning": w.open_card({"sign": "sun", "title": c.say("c_morning"), "sub": c.say("day", "3"), "stop": true, "tiles": [{"pic": "carrot", "sign": "news"}, {"pic": "berries", "n": 3, "face": "face_leina"}, {"pic": "leaf", "sign": "sprout"}, {"pic": "garden", "sign": "tick"}, {"pic": "torch", "sign": "tick"}]})
	elif opt.page == "bag": w.open_bag(c.goal_id())
	else: w.show_page(opt.page)
	if opt.filter != "": w._filter(opt.filter)
	if opt.focus != "": w._focus(opt.focus)
	for b in (opt.press as String).split(",", false): w.press(b)


func _process(_d: float) -> void:
	frames += 1
	if opt.shot != "" and frames == 6:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(opt.shot)
		get_tree().quit()
