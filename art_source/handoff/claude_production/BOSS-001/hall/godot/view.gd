extends Node3D
# Test scene. -- --jobs=last,east,start,entrance,plan --out=/dir [--mark=1] [--cool=0.5] [--size=8] [--at=x,z]
const PLACES := {
	# the still camera of the game in the last hall: middle of the hall (tile 56.5, 13.0), 0.45 m higher like in stage.gd, Simm at each edge
	"still": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(43.6, 0, 12.2), "boss": Vector3(45.2, 0, 10.32)},
	"still_n": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(44.0, 0, 6.75), "boss": Vector3(45.2, 0, 10.32)},
	"still_s": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(46.6, 0, 14.05), "boss": Vector3(45.2, 0, 10.32)},
	"still_w": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(39.55, 0, 10.8), "boss": Vector3(45.2, 0, 10.32)},
	"still_e": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(50.85, 0, 10.8), "boss": Vector3(45.2, 0, 10.32)},
	"still_sw": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(39.6, 0, 14.0), "boss": Vector3(45.2, 0, 10.32)},
	"still_se": {"scene": "hall", "at": Vector3(45.2, 0.45, 10.4), "simm": Vector3(50.8, 0, 14.0), "boss": Vector3(45.2, 0, 10.32)},
	"last": {"scene": "hall", "at": Vector3(45.2, 0, 10.6), "simm": Vector3(43.0, 0, 12.6), "boss": Vector3(45.2, 0, 10.32)},
	"east": {"scene": "hall", "at": Vector3(45.6, 0, 22.4), "simm": Vector3(44.6, 0, 23.0)},
	"start": {"scene": "hall", "at": Vector3(25.8, 0, 21.8), "simm": Vector3(25.6, 0, 23.2)},
	"door": {"scene": "hall", "at": Vector3(45.2, 0, 15.6), "simm": Vector3(45.2, 0, 16.2)},
	"cor": {"scene": "hall", "at": Vector3(35.0, 0, 22.8), "simm": Vector3(35.0, 0, 22.8)},
	"west": {"scene": "hall", "at": Vector3(12.0, 0, 23.2), "simm": Vector3(11.0, 0, 23.2)},
	"southwest": {"scene": "hall", "at": Vector3(15.2, 0, 38.4), "simm": Vector3(14.0, 0, 38.4)},
	"south": {"scene": "hall", "at": Vector3(36.8, 0, 37.6), "simm": Vector3(36.0, 0, 38.4)},
	"entrance": {"scene": "entrance", "at": Vector3(0, 0, 2.2), "simm": Vector3(0, 0, 2.8)},
	"plan": {"scene": "hall", "at": Vector3(29.6, 0, 24.8)},
}
var opt := {"jobs": "last,east,start,entrance", "out": "/tmp", "size": "8.0", "src": "../work"}
var jobs: PackedStringArray
var E: Dictionary
var lit: Array
var cam := Camera3D.new()
var stage: Node3D
var j := -1
var f := 0
var lava: ShaderMaterial

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.trim_prefix("--").split("=", true, 1)
		opt[kv[0]] = kv[1] if kv.size() > 1 else "1"
	var src := ProjectSettings.globalize_path("res://") + String(opt.src)
	E = JSON.parse_string(FileAccess.get_file_as_string(src + "/env.json"))
	lit = JSON.parse_string(FileAccess.get_file_as_string(src + "/lights.json"))
	var sh := Shader.new()
	sh.code = FileAccess.get_file_as_string(src + "/lava.gdshader")
	lava = ShaderMaterial.new()
	lava.shader = sh
	lava.set_shader_parameter("cool", float(opt.get("cool", 0.0)))
	jobs = String(opt.jobs).split(",")
	add_child(cam)
	cam.current = true
	_next(src)

func glb(p: String) -> Node3D:
	if p.begins_with("res://"): return (load(p) as PackedScene).instantiate()
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	if d.append_from_file(p, s) != OK: push_error("cannot read " + p)
	return d.generate_scene(s)

func _next(src: String) -> void:
	j += 1
	f = 0
	if j >= jobs.size():
		get_tree().quit()
		return
	var old := stage.name if stage else &""
	if stage:
		stage.free()
	stage = Node3D.new()
	add_child(stage)
	var c: Dictionary = PLACES[jobs[j]]
	var P: Dictionary = E[c.scene].duplicate()
	for kv in String(opt.get("set", "")).split(",", false): P[kv.split(":")[0]] = float(kv.split(":")[1]) if kv.split(":")[1].is_valid_float() else kv.split(":")[1]
	var we := WorldEnvironment.new()
	we.environment = Look.environment(P)
	if String(P.get("ambient_color", "")) != "":
		we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		we.environment.ambient_light_color = Color(P.ambient_color)
	stage.add_child(we)
	stage.add_child(Look.sun(P))
	stage.add_child(Look.fill(P))
	stage.add_child(Look.face(P))
	stage.add_child(Look.bounce(P))
	var m := glb(src + "/" + c.scene + ".glb")
	stage.add_child(m)
	var tris := 0
	var names := {}
	for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(i)
			names[mat.resource_name] = names.get(mat.resource_name, 0) + 1
			tris += mi.mesh.surface_get_array_index_len(i) / 3
			if mat.resource_name.begins_with("lava"): mi.set_surface_override_material(i, lava)
			if mat.resource_name.begins_with("lava"): mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	print(jobs[j], " triangles ", tris, " materials ", names)
	for l in lit:
		if l.scene != c.scene: continue
		var o := OmniLight3D.new()
		o.position = Vector3(l.at[0], l.at[1], l.at[2])
		o.light_color = Color(l.color)
		o.light_energy = float(l.energy) * float(P.light_scale)
		o.omni_range = l.range
		o.omni_attenuation = P.light_attenuation
		o.light_specular = P.light_specular
		stage.add_child(o)
	if c.has("simm") and not opt.has("empty"):
		var s := glb("res://assets/simm.glb")
		s.position = c.simm
		stage.add_child(s)
		Look.people(s)
	if c.has("boss") and not opt.has("empty"):
		var b := MeshInstance3D.new()
		var cm := CapsuleMesh.new()
		cm.radius = 0.8
		cm.height = 2.45
		b.mesh = cm
		var bm := StandardMaterial3D.new()
		bm.albedo_color = Color("6d5a52")
		bm.roughness = 0.95
		b.material_override = bm
		b.position = c.boss + Vector3(0, 1.225, 0)
		stage.add_child(b)
	if opt.has("mark") and c.has("simm"):
		_mark(c.simm, 0.75)
		_mark(c.at + Vector3(2.6, 0, 1.4), 0.9)
		var q := MeshInstance3D.new()
		var qm := PlaneMesh.new()
		qm.size = Vector2(5.0, 0.8)
		q.mesh = qm
		q.material_override = _paint(Color(1.0, 0.72, 0.18, 0.55))
		q.position = c.at + Vector3(-3.4, 0.02, 2.4)
		stage.add_child(q)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.5
	cam.far = 120.0
	var at: Vector3 = c.at
	if opt.has("at"): at = Vector3(float(String(opt.at).split(",")[0]), at.y, float(String(opt.at).split(",")[1]))
	if jobs[j] == "plan":
		cam.size = 46.0
		cam.rotation_degrees = Vector3(-90, 0, 0)
		cam.position = at + Vector3(0, 40, 0)
	else:
		cam.size = float(opt.size)
		cam.rotation_degrees = Vector3(-39.8, 0, 0)
		cam.position = at + cam.basis.z * 20.0

func _paint(col: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = col
	return m

func _mark(p: Vector3, r: float) -> void:
	for k in 2:
		var q := MeshInstance3D.new()
		if k == 0:
			var t := TorusMesh.new()
			t.inner_radius = r - 0.09
			t.outer_radius = r
			q.mesh = t
			q.scale.y = 0.1
			q.material_override = _paint(Color(1.0, 0.80, 0.25, 1.0))
		else:
			var d := CylinderMesh.new()
			d.top_radius = r - 0.05
			d.bottom_radius = r - 0.05
			d.height = 0.01
			q.mesh = d
			q.material_override = _paint(Color(1.0, 0.62, 0.15, 0.35))
		q.position = p + Vector3(0, 0.02, 0)
		stage.add_child(q)

func _process(_d: float) -> void:
	f += 1
	if f == 8:
		get_viewport().get_texture().get_image().save_png("%s/view_%s.png" % [opt.out, jobs[j]])
		_next(ProjectSettings.globalize_path("res://") + String(opt.src))
