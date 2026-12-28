extends Node3D
# Draws the moss creature in several states. Arguments after "--": the GLB, the folder for the pictures.
# Camera of the game: 39.8 degrees down, orthographic. The first four are turned round, the others show heads, faces, melting and night.

const SHOTS := [
	{"yaw": 0.0}, {"yaw": 40.0}, {"yaw": 90.0}, {"yaw": 180.0},
	{"yaw": 15.0, "top": "top_curl"}, {"yaw": -15.0, "top": "top_mushrooms"}, {"yaw": 15.0, "top": "top_leaves"}, {"yaw": -15.0, "top": "top_bell"},
	{"yaw": 10.0, "mouth": "mouth_round", "top": "top_leaves"}, {"yaw": 10.0, "eyes": "eyes_closed", "melt": 0.35, "top": "top_leaves"}, {"yaw": 10.0, "eyes": "eyes_closed", "melt": 0.7, "top": "top_leaves"}, {"yaw": 10.0, "night": true, "top": "top_leaves"}]
var root: Node3D
var body: Node3D
var sun: DirectionalLight3D
var face: DirectionalLight3D
var env: Environment
var n := 0
var frames := 0
var args := []


func _ready() -> void:
	args = OS.get_cmdline_user_args()
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(args[0], st)
	root = doc.generate_scene(st)
	body = Node3D.new()
	body.add_child(root)
	add_child(body)
	for q: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var s := ShaderMaterial.new()
		s.shader = load("res://moss.gdshader")
		s.set_shader_parameter("hem", 1.0 if q.name == &"body" else 0.0)
		if str(q.name).begins_with("top_"): s.set_shader_parameter("lift", 0.45)
		q.material_override = s
		q.layers = 3
	var we := WorldEnvironment.new()
	env = Look.environment({"back": "5b4b42"})
	we.environment = env
	add_child(we)
	sun = Look.sun()
	face = Look.face()
	add_child(sun)
	add_child(face)
	var floor_ := MeshInstance3D.new()
	floor_.mesh = PlaneMesh.new()
	floor_.mesh.size = Vector2(6, 6)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("8d7f72")
	m.roughness = 1.0
	floor_.mesh.material = m
	add_child(floor_)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 1.05
	cam.rotation_degrees.x = -39.8
	add_child(cam)
	cam.position = Vector3(0, 0.30, 0) + cam.basis.z * 4.0


func _process(_d: float) -> void:
	if n >= SHOTS.size(): return
	frames += 1
	var s: Dictionary = SHOTS[n]
	if frames == 1:
		body.rotation_degrees.y = s.yaw
		var melt: float = s.get("melt", 0.0)
		body.position.y = -0.16 * melt
		for q: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
			q.visible = str(q.name) in ["body", s.get("eyes", "eyes_open"), s.get("mouth", "mouth_smile"), s.get("top", "top_mushrooms")]
			(q.material_override as ShaderMaterial).set_shader_parameter("melt", melt)
			(q.material_override as ShaderMaterial).set_shader_parameter("dark", 1.0 if s.has("night") else 0.0)
		sun.light_color = Color("8fb2ff") if s.has("night") else Color("ffdfae")
		sun.light_energy = 0.85 if s.has("night") else 2.7
		face.light_color = Color("dcd0e4") if s.has("night") else Color("fff0cc")
		face.light_energy = 1.0 if s.has("night") else 1.8
		env.background_color = Color("2a3040") if s.has("night") else Color("5b4b42")
	if frames < 5: return
	await RenderingServer.frame_post_draw
	if frames != 5: return
	get_viewport().get_texture().get_image().save_png("%s/%02d.png" % [args[1], n])
	n += 1
	frames = 0
	if n >= SHOTS.size(): get_tree().quit()
