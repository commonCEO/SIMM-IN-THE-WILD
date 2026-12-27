extends Node3D
# Asset viewer. User args: [--people=1 the light and the painted material that people get in the scene] --glb=a.glb[,b.glb] --views=yaw:pitch[:zoom[:targety]],... --out=prefix [--anim=name@t] [--size=h] [--gap=m] [--ground=soil|grass|studio|none] [--clay=1]
var opt := {"views": "0:12", "out": "/tmp/v", "size": "1.9", "gap": "1.2", "ground": "soil", "anim": "", "fov": "20", "blend": ""}
var cam: Camera3D
var views: PackedStringArray
var i := -1
var f := 0
var mid := 0.9

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		if kv.size() == 2: opt[kv[0]] = kv[1]
	var we := WorldEnvironment.new()
	we.environment = Look.environment({"back": "b4ada0" if opt.ground == "studio" else "6d7a50"})
	add_child(we)
	var sp := {"shadow_far": 40.0}
	for kv in String(opt.get("set", "")).split(",", false): sp[kv.split(":")[0]] = float(kv.split(":")[1])
	add_child(Look.sun(sp))
	add_child(Look.fill())
	if opt.has("people"):
		add_child(Look.face())
		add_child(Look.bounce())
	if opt.ground != "none":
		var g := MeshInstance3D.new()
		var p := PlaneMesh.new()
		p.size = Vector2(60, 60)
		g.mesh = p
		var m := StandardMaterial3D.new()
		m.albedo_color = {"soil": Color("c9a56b"), "studio": Color("9a948a")}.get(opt.ground, Color("7f8a35"))
		m.roughness = 1.0
		g.material_override = m
		add_child(g)
	var paths: PackedStringArray = opt.glb.split(",")
	for k in paths.size():
		var n := _load(paths[k])
		n.position.x += (k - (paths.size() - 1) / 2.0) * float(opt.gap)
		add_child(n)
		if opt.has("people") and not opt.has("clay"): Look.people(n, {}, _key(paths[k]) if opt.has("key") else null)
		if opt.has("clay"):
			var plain := StandardMaterial3D.new()
			plain.albedo_color = Color("c4bcae")
			plain.roughness = 1.0
			for mi in n.find_children("*", "MeshInstance3D", true, false): mi.material_override = plain
		if opt.anim != "":
			var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if ap:
				var parts: PackedStringArray = opt.anim.split("@")
				if ap.has_animation(parts[0]):
					ap.play(parts[0])
					ap.seek(float(parts[1]) if parts.size() > 1 else 0.0, true)
					ap.pause()
		if opt.blend != "":
			for mi in n.find_children("*", "MeshInstance3D", true, false):
				var bi: int = mi.find_blend_shape_by_name(opt.blend)
				if bi >= 0: mi.set_blend_shape_value(bi, 1.0)
	cam = Camera3D.new()
	cam.fov = float(opt.fov)
	cam.near = 0.1
	cam.far = 200
	add_child(cam)
	cam.current = true
	mid = float(opt.size) * 0.5
	views = opt.views.split(",")
	_next()

func _load(p: String) -> Node3D:
	if p.begins_with("res://"):
		return (load(p) as PackedScene).instantiate()
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	var err := d.append_from_file(p, s)
	if err != OK: push_error("cannot read %s" % p)
	return d.generate_scene(s)

func _key(p: String) -> Texture2D:
	# --key=1 together with --people=1: the light of the key picture on top of the plain texture, from <model>_key.png
	var im := Image.load_from_file(p.replace(".glb", "_key.png"))
	if im == null:
		push_error("no light picture beside %s" % p)
		return null
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

func _next() -> void:
	i += 1
	if i >= views.size():
		get_tree().quit()
		return
	var v: PackedStringArray = views[i].split(":")
	var yaw := deg_to_rad(float(v[0]))
	var pitch := deg_to_rad(float(v[1]))
	var zoom := float(v[2]) if v.size() > 2 else 1.0
	var ty := float(v[3]) if v.size() > 3 else mid
	var dist := float(opt.size) * 0.62 / tan(deg_to_rad(cam.fov) / 2) / zoom
	var dir := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	cam.position = Vector3(0, ty, 0) + dir * dist
	cam.look_at(Vector3(0, ty, 0))
	f = 0

func _process(_d: float) -> void:
	f += 1
	if f == 5:
		set_process(false)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%d.png" % [opt.out, i])
		_next()
		set_process(true)
