extends Control
# Shows the HUD on a flat colour or a picture. User args: --shot=file --state=name --bg=file
const Hud := preload("res://ui/hud.gd")
func _ready() -> void:
	var o := {"shot": "", "state": "key", "bg": ""}
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		if kv.size() == 2: o[kv[0]] = kv[1]
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	if o.bg != "":
		var tr := TextureRect.new()
		tr.texture = ImageTexture.create_from_image(Image.load_from_file(o.bg))
		tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		add_child(tr)
	var h := Hud.new()
	add_child(h)
	var T := [["hand", true], ["axe", true], ["pickaxe", true], ["bow_arrow", true], ["leaf", true], ["rod", true]]
	if o.state != "key": T = [["hand", true], ["axe", true], ["pickaxe", false], ["bow_arrow", false], ["torch", false], ["rod", false]]
	for x in T: h.v.tools.append({"pic": x[0], "have": x[1]})
	if o.state == "key":
		h.v.frame = true
	else:
		h.v.merge({"numbers": true, "pad": o.state.begins_with("pad"), "level": 1, "xp": 0.4, "tool": 1, "tool_name": "Kirves", "tool_show": 1.0, "food": 46.0, "food_show": 1.0, "hearts": 3.5,
			"sky": "dusk" if "dusk" in o.state else ("night" if "night" in o.state else "day"), "sky_left": 0.6, "points": 1, "bag": {"used": 6, "slots": 20},
			"goal": {"pic": "pickaxe", "text": "Tee kirka", "need": [{"pic": "wood", "have": 3, "need": 3}, {"pic": "stone", "have": 1, "need": 3}, {"pic": "fiber", "have": 0, "need": 1}]},
			"rows": [{"pic": "wood", "text": "+1 Puit", "a": 1.0}, {"pic": "stone", "text": "+1 Kivi", "a": 1.0}]}, true)
		if "talk" in o.state:
			h.v.bubble = {"at": Vector2(760, 420) * size.x / 2048.0, "name": "Leina", "text": "Tere, Simm! Too mulle kolm porgandit.", "need": [{"pic": "carrot", "have": 1, "need": 3}], "gives": [{"pic": "herbs", "n": 4}, {"pic": "wood", "n": 8}],
				"acts": [{"key": "a", "text": "Anna", "on": false}, {"key": "b", "text": "Head aega"}]}
		else:
			h.v.prompt = {"at": Vector2(880, 560) * size.x / 2048.0, "key": "a", "text": "Korja", "pic": ""}
	if o.shot != "":
		for i in 4: await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(o.shot)
		get_tree().quit()
