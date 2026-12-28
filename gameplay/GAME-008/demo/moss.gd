extends Node3D
# A creature of moss and mist. It has no skeleton: a body, a face that can change, one of four things on its head, and mist at the hem.
# The rules are in night.gd. This file only draws where it is, where it looks and how much of it is still there.

const TOPS := ["top_curl", "top_mushrooms", "top_leaves", "top_bell"]
const TINT := ["ffffff", "fff4d8", "e4f4ea", "f0f0ff"]
const PUFFS := 7

var body: Node3D
var face := {}
var head: Node3D
var kind := 0
var at := Vector2.ZERO                   # on the ground
var yaw := 0.0
var want := 0.0
var t := 0.0
var moving := 0.0                        # 0..1
var melt := 0.0                          # 0 whole, 1 only mist
var oh := false                          # surprised by the light
var size := 1.0
var tuft := false
var _mats := []
var _puffs := []
var _blink := 1.5
var _rng := RandomNumberGenerator.new()


func _init(k := 0, is_tuft := false) -> void:
	# is_tuft: only a small heap of moss without a face, with what the creature had collected
	kind = k % 4
	tuft = is_tuft
	t = k * 1.9
	size = [1.0, 0.92, 1.06, 0.96][kind]
	if tuft: size = 0.42
	_rng.seed = 11 + k
	body = Node3D.new()
	add_child(body)
	var m: Node3D = (load("res://assets/moss.glb") as PackedScene).instantiate()
	body.add_child(m)
	for n in ["eyes_open", "eyes_closed", "mouth_smile", "mouth_round"]: face[n] = m.find_child(n, true, false)
	for q in TOPS:
		m.find_child(q, true, false).visible = q == TOPS[kind]
		if q == TOPS[kind]: head = m.find_child(q, true, false)
	for q: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		var s := ShaderMaterial.new()
		s.shader = load("res://moss.gdshader")
		s.set_shader_parameter("hem", 1.0 if q.name == &"body" else 0.0)
		if q.name in TOPS: s.set_shader_parameter("lift", 0.45)
		if q.name == &"body": s.set_shader_parameter("tint", Color(TINT[kind]))
		q.material_override = s
		q.layers = 3                     # the soft lights of the people reach it too
		_mats.append(s)
	var soft := GradientTexture2D.new()
	soft.gradient = Gradient.new()
	soft.gradient.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
	soft.gradient.colors = PackedColorArray([Color(1, 1, 1, 0.75), Color(1, 1, 1, 0.38), Color(1, 1, 1, 0)])
	soft.fill = GradientTexture2D.FILL_RADIAL
	soft.fill_from = Vector2(0.5, 0.5)
	soft.fill_to = Vector2(0.5, 0.0)
	soft.width = 64
	soft.height = 64
	for i in PUFFS:
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		mat.albedo_texture = soft
		mat.proximity_fade_enabled = true
		mat.proximity_fade_distance = 0.05
		mat.render_priority = 1
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE * 0.42
		quad.material = mat
		var p := MeshInstance3D.new()
		p.mesh = quad
		p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(p)
		_puffs.append([p, mat, i * TAU / PUFFS])


func look(way: Vector2) -> void:
	if way.length() > 0.01: want = atan2(way.x, way.y)


func step(dt: float, dark := 1.0) -> void:
	t += dt
	yaw = lerp_angle(yaw, want, 1.0 - exp(-6.0 * dt))
	var sway := sin(t * 4.4) * moving
	var press := 1.0 + 0.022 * sin(t * 2.2) - 0.035 * absf(sway) - 0.22 * melt
	body.scale = Vector3(1.5 - 0.5 * press + 0.25 * melt, press, 1.5 - 0.5 * press + 0.25 * melt)
	body.rotation = Vector3(0.05 * moving, 0.0, 0.09 * sway)
	body.position.y = 0.012 + 0.030 * absf(sway) - 0.16 * melt
	head.rotation = Vector3(0.10 * sin(t * 1.7) - 0.12 * moving, 0.0, 0.10 * sin(t * 2.3 + 1.0) - 0.14 * sway)
	_blink -= dt
	if _blink < -0.16: _blink = _rng.randf_range(1.6, 4.5)
	# first it is surprised, then it closes its eyes, smiles and sinks into the mist
	var gone := melt > 0.22
	var shut := _blink < 0.0 and not oh or gone
	face["eyes_open"].visible = not shut
	face["eyes_closed"].visible = shut
	face["mouth_round"].visible = oh and not gone
	face["mouth_smile"].visible = not oh or gone
	for s in _mats:
		s.set_shader_parameter("melt", melt)
		s.set_shader_parameter("dark", dark)
	body.visible = melt < 1.0
	# mist: a low ring that drifts round the hem. While the creature melts it grows, rises and thins out
	var puff := sin(clampf(melt, 0.0, 1.0) * PI)
	for q in _puffs:
		var a: float = q[2] + t * 0.35
		var r := 0.23 + 0.12 * melt
		q[0].position = Vector3(cos(a) * r, 0.085 + 0.02 * sin(t * 1.3 + q[2] * 3.0) + 0.20 * melt * (0.4 + fmod(q[2] * 0.77, 1.0)), sin(a) * r)
		q[0].scale = Vector3.ONE * (0.75 + 0.18 * sin(q[2] * 5.0 + t * 0.9) + 0.9 * melt)
		var c := Color(0.80, 0.90, 0.90).lerp(Color(0.52, 0.66, 0.78), dark)
		q[1].albedo_color = Color(c, (0.50 + 0.40 * puff) * clampf((1.0 - melt) * 4.0, 0.0, 1.0) if melt < 1.0 else 0.0)
	if tuft:
		for n in face: face[n].visible = false
		body.scale = Vector3(1.0, 0.72 + 0.02 * sin(t * 2.0), 1.0)
	transform = Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3.ONE * size), Vector3(at.x, 0.0, at.y))


func top() -> Vector3:
	return global_position + Vector3(0, 0.62 * size, 0)


func eyes() -> Vector3:
	return to_global(Vector3(0, 0.30, 0.17))
