extends Node3D
# Test scene. -- --jobs=fight,gap,start,... --out=/dir [--marks=1] [--bloom=1] [--empty=1] [--id=1]
const PLACES := {                   # Simm in tiles; the camera of the game follows as in stage.gd
	"fight": [39.6, 53.6], "fight_n": [40.0, 46.6], "fight_s": [43.5, 55.6], "fight_w": [34.7, 52.0], "fight_e": [48.4, 50.0], "fight_se": [48.4, 55.4], "fight_sw": [34.6, 55.4],
	"start": [31.0, 41.0], "way1": [31.1, 44.0], "way2": [31.3, 47.5], "bend": [31.5, 50.5], "gap": [33.6, 50.5], "plan": [36.0, 46.0]}
var opt := {"jobs": "fight,gap,start", "out": "/tmp"}
var jobs: PackedStringArray
var cam := Camera3D.new()
var simm: Node3D
var boss: Node3D
var j := -1
var f := 0
var made: Dictionary

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	jobs = String(opt.jobs).split(",")
	var t0 := Time.get_ticks_msec()
	var root := Node3D.new()
	add_child(root)
	made = load("res://grove.gd").build(root)
	print("built in %d ms, nodes %d" % [Time.get_ticks_msec() - t0, root.get_child_count()])
	var we := WorldEnvironment.new()
	we.environment = made.env if not opt.has("mask") else Environment.new()
	add_child(we)
	if opt.has("bloom"): made.bloom.visible = true
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 8.0
	cam.near = 0.5
	cam.far = 60.0
	cam.rotation_degrees = Vector3(-39.8, 0, 0)
	add_child(cam)
	cam.current = true
	simm = load("res://assets/simm.glb").instantiate()
	simm.basis = Basis(Vector3.RIGHT, -deg_to_rad(10.0)) * Basis(Vector3.UP, 0.5)
	add_child(simm)
	load("res://look.gd").people(simm)
	var tree := "%s" % opt.get("tree", "")
	if tree != "" and FileAccess.file_exists(tree):
		var d := GLTFDocument.new()
		var s := GLTFState.new()
		d.append_from_file(tree, s)
		boss = d.generate_scene(s)
		load("res://look.gd").people(boss)
		for k in ["blossoms", "eyes_closed", "brows_soft", "mouth_jagged", "mouth_smile"]:      # awake, not yet a friend
			var q := boss.find_child(k, true, false) as Node3D
			if q: q.visible = false
		var ap := boss.find_child("AnimationPlayer", true, false) as AnimationPlayer
		if ap:
			ap.play(opt.get("clip", "idle"))
			ap.seek(float(opt.get("time", "0.4")), true)
			ap.pause()
	else:
		boss = _stand_in()
	boss.position = Vector3(33.2, 0, 40.72)
	add_child(boss)
	if opt.has("empty"):
		simm.visible = false
		boss.visible = false
	if opt.has("mask"): _mask(root)
	if opt.has("marks"): _marks()
	if opt.has("vary"):                    # --vary=blur:1;far:27.5|plain:1|treesun:0 : the first place, once for each group of changes
		var first := jobs[0]
		jobs = []
		for v in String(opt.vary).split("|"): jobs.append(first)
	_next()

func _mask(root: Node3D) -> void:        # the free floor white, all that stands black: measure.py counts what is hidden. --mask=2: only the floor
	simm.visible = false
	boss.visible = false
	var dark := StandardMaterial3D.new()
	dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dark.albedo_color = Color.BLACK
	for m in root.find_children("*", "GeometryInstance3D", true, false):
		m.material_override = dark
		if m is MultiMeshInstance3D or String(opt.mask) == "2" and m.name != "ground": m.visible = false
	var free: Array = JSON.parse_string(FileAccess.get_file_as_string("res://free.json"))
	for i in free.size():
		var q := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(free[i][2], free[i][3]) * 0.8
		q.mesh = pm
		var c := dark.duplicate()
		c.albedo_color = Color(1, 0, 0) if i == free.size() - 1 else Color(0, 1, 0)
		q.material_override = c
		q.position = Vector3((free[i][0] + free[i][2] * 0.5) * 0.8, 0.0125 + 0.0001 * i, (free[i][1] + free[i][3] * 0.5) * 0.8)
		add_child(q)

func _change(v: String) -> void:
	var L := []
	for l in find_children("*", "DirectionalLight3D", true, false): L.append(l)
	for kv in v.split(";", false):
		var k := kv.split(":")
		var x := float(k[1])
		match k[0]:
			"blur": L[0].shadow_blur = x
			"far": L[0].directional_shadow_max_distance = x
			"op": L[0].shadow_opacity = x
			"treesun": L[1].visible = x > 0.0
			"treefar": L[1].directional_shadow_max_distance = x
			"grass":
				for m in find_children("*", "MultiMeshInstance3D", true, false): m.visible = x > 0.0
			"plain":
				var g := find_child("ground", true, false) as MeshInstance3D
				var c := StandardMaterial3D.new()
				c.albedo_color = Color("6f8238")
				c.roughness = 1.0
				g.material_override = c if x > 0.0 else g.material_override

func _stand_in() -> Node3D:              # as wide and high as the tree will be
	var n := Node3D.new()
	for q in [[CylinderMesh.new(), Vector3(0.8, 1.9, 0.8), 0.95, "7a4526"], [SphereMesh.new(), Vector3(1.7, 1.2, 1.5), 2.3, "2f6a2c"]]:
		var m := MeshInstance3D.new()
		m.mesh = q[0]
		m.scale = q[1] * (Vector3(1, 0.5, 1) if q[0] is CylinderMesh else Vector3.ONE)
		m.position.y = q[2]
		var c := StandardMaterial3D.new()
		c.albedo_color = Color(q[3])
		c.roughness = 0.95
		m.material_override = c
		n.add_child(m)
	return n

func _marks() -> void:
	for q in [[39.0, 53.0, 1.1, 0.4], [44.5, 48.5, 0.9, 0.9], [46.0, 53.0, 1.4, 0.0], [36.0, 48.0, 0.8, 0.6]]:
		var m := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2.ONE * 2.1 * q[2]
		m.mesh = pm
		var mat := ShaderMaterial.new()
		mat.shader = load("res://mark.gdshader")
		mat.set_shader_parameter("wide", q[2])
		mat.set_shader_parameter("p", q[3])
		m.material_override = mat
		m.position = Vector3(q[0] * 0.8, 0.02, q[1] * 0.8)
		add_child(m)

func _next() -> void:
	j += 1
	f = 0
	if j >= jobs.size():
		get_tree().quit()
		return
	var a: Array = PLACES[jobs[j]]
	if opt.has("vary"): _change(String(opt.vary).split("|")[j])
	simm.position = Vector3(a[0] * 0.8, 0, a[1] * 0.8)
	var to := simm.position + Vector3(0, 0, -0.35)
	var view := get_viewport().get_visible_rect().size
	if jobs[j].begins_with("fight"):
		var spare := maxf(0.0, 6.0 + 0.3 - 4.0 * view.x / view.y)
		to = Vector3(clampf(simm.position.x, 33.2 - spare, 33.2 + spare), 0, maxf(41.2, simm.position.z - 3.55))
	cam.position = to + cam.basis.z * 22.0 + Vector3(0, 0.45, 0)
	if jobs[j] == "plan":
		cam.rotation_degrees = Vector3(-90, 0, 0)
		cam.size = 28.0
		cam.position = to + Vector3(0, 40, 0)

func _process(_d: float) -> void:
	f += 1
	if f == 6:
		var img := get_viewport().get_texture().get_image()
		img.save_png("%s/%s%s%s.png" % [opt.out, jobs[j], str(j) if opt.has("vary") else "", opt.get("tag", "")])
		print(jobs[j], " objects ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME), " triangles ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		_next()
