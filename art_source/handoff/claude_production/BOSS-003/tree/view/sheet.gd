extends Node3D
# Draws a list of pictures of the tree boss with the light of the project and the camera of the game (orthographic, 39.8 degrees down, from the south).
# usage: godot --path view -- jobs.json   A job: {out, clip, t, yaw, pitch, high (metres of picture height), aim [x,y,z], eyes, brows, mouth, cool, plain, dim, give}
var cam: Camera3D
var model: Node3D
var ap: AnimationPlayer
var jobs: Array
var i := -1
var f := 0
var mat: ShaderMaterial
var suns: Array = []
var env: Environment
var box: MeshInstance3D
const FACE := ["eyes_open", "eyes_closed", "brows_grumpy", "brows_soft", "mouth_jagged", "mouth_round", "mouth_smile"]

func tex(p: String) -> Texture2D:
	var im := Image.load_from_file(p)
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)

func _ready() -> void:
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	jobs = spec.jobs
	var we := WorldEnvironment.new()
	env = Look.environment({"back": "3a2f2a"})
	we.environment = env
	add_child(we)
	for l in [Look.sun({"shadow_far": 40.0}), Look.fill(), Look.face(), Look.bounce()]:
		add_child(l)
		suns.append([l, l.light_energy])
	var g := MeshInstance3D.new()
	var p := PlaneMesh.new()
	p.size = Vector2(60, 60)
	g.mesh = p
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("55463f")
	m.roughness = 1.0
	g.material_override = m
	add_child(g)
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	if d.append_from_file(spec.dir + "/tree.glb", s) != OK: push_error("cannot read the model")
	model = d.generate_scene(s)
	add_child(model)
	ap = model.find_child("AnimationPlayer", true, false)
	var names := []
	for a in ap.get_animation_list(): names.append("%s %.3f" % [a, ap.get_animation(a).length])
	print("CLIPS ", ap.get_animation_list().size(), " ", names)
	var sk: Skeleton3D = model.find_children("*", "Skeleton3D", true, false)[0]
	var bones := []
	for b in sk.get_bone_count(): bones.append(sk.get_bone_name(b))
	print("BONES ", bones.size(), " ", bones)
	var parts := []
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false): parts.append(mi.name)
	print("PARTS ", parts)
	mat = ShaderMaterial.new()
	mat.shader = load("res://tree.gdshader")
	mat.set_shader_parameter("hot", tex(spec.dir + "/tree_hot.png"))
	mat.set_shader_parameter("cold", tex(spec.dir + "/tree_cool.png"))
	mat.set_shader_parameter("glow", tex(spec.dir + "/tree_glow.png"))
	box = MeshInstance3D.new()                       # a stand-in for the present, only for the picture
	var bm := BoxMesh.new()
	bm.size = Vector3(0.34, 0.28, 0.34)
	box.mesh = bm
	var bb := StandardMaterial3D.new()
	bb.albedo_color = Color("5fa06a")
	bb.roughness = 1.0
	box.material_override = bb
	box.layers = 3
	add_child(box)
	cam = Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.1
	cam.far = 60
	add_child(cam)
	cam.current = true
	_next()

func _next() -> void:
	i += 1
	if i >= jobs.size():
		get_tree().quit()
		return
	var j: Dictionary = jobs[i]
	ap.play(j.get("clip", "idle"))
	ap.seek(float(j.get("t", 0.0)), true)
	ap.pause()
	model.rotation_degrees.y = float(j.get("yaw", 0))
	for n in FACE: model.find_child(n, true, false).visible = n in [j.get("eyes", "eyes_open"), j.get("brows", "brows_soft"), j.get("mouth", "mouth_jagged")]
	mat.set_shader_parameter("cool", float(j.get("cool", 0.0)))
	model.find_child("blossoms", true, false).visible = float(j.get("cool", 0.0)) > 0.5
	for mi: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		mi.layers = 3
		mi.material_override = null if j.has("plain") else mat
	var k := float(j.get("dim", 1.0))
	for l in suns: l[0].light_energy = l[1] * k
	env.ambient_light_energy = 0.34 * lerpf(k, 1.0, 0.4)
	box.visible = j.has("give")
	if j.has("give"): box.position = Vector3(j.give[0], j.give[1], j.give[2])
	var pitch := deg_to_rad(float(j.get("pitch", 39.8)))
	var a: Array = j.get("aim", [0, 1.0, 0])
	var c := Vector3(a[0], a[1], a[2])
	cam.size = float(j.get("high", 3.6))
	cam.position = c + Vector3(0, sin(pitch), cos(pitch)) * 12.0
	cam.look_at(c)
	f = 0

func _process(_d: float) -> void:
	f += 1
	if f == 4:
		set_process(false)
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(jobs[i].out)
		_next()
		set_process(true)
