extends Node3D
# Nups, moved by script: it has no skeleton, only a body, a head, two antennae, two arms and lids that close.
# It hops after Simm, sways while it waits, waves for a hello and leans its head into a pat.

const HOP := 0.34                        # seconds for one hop

var body: Node3D
var head: Node3D
var arms := {}
var ears := {}
var lids: MeshInstance3D
var lean := 17.0
var size := 1.0
var at := Vector2.ZERO                   # on the ground
var yaw := 0.0
var want := 0.0
var t := 0.0
var hop := 0.0                           # 0..1 inside a hop
var moving := false
var joy := 0.0                           # seconds of being petted that are left
var wave := 0.0                          # seconds of waving that are left
var _blink := 1.5
var _shine := []                         # the antennae, which glow in the dark
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	_rng.seed = 5
	var m: Node3D = (load("res://assets/nups.glb") as PackedScene).instantiate()
	add_child(m)
	for q in m.find_children("*", "MeshInstance3D", true, false): q.layers = 3
	body = m.find_child("body", true, false)
	head = m.find_child("head", true, false)
	for s in ["l", "r"]:
		arms[s] = m.find_child("arm_" + s, true, false)
		ears[s] = m.find_child("antenna_" + s, true, false)
		for q in [ears[s]] + ears[s].find_children("*", "MeshInstance3D", true, false):
			if not q is MeshInstance3D: continue
			var mat := (q.mesh.surface_get_material(0) as BaseMaterial3D).duplicate() as BaseMaterial3D
			mat.emission_enabled = true
			mat.emission = Color.BLACK
			mat.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			mat.emission_texture = mat.albedo_texture
			q.set_surface_override_material(0, mat)
			_shine.append(mat)
	lids = m.find_child("lids", true, false)


func glow(dark: float) -> void:
	for m in _shine: m.emission = Color(2.4, 2.4, 1.5) * dark


func face(way: Vector2) -> void:
	if way.length() > 0.01: want = atan2(way.x, way.y)


func step(dt: float) -> void:
	t += dt
	joy = maxf(0.0, joy - dt)
	wave = maxf(0.0, wave - dt)
	yaw = lerp_angle(yaw, want, 1.0 - exp(-10.0 * dt))
	if moving or hop > 0.0 or joy > 1.0:
		hop += dt / HOP
		if hop >= 1.0: hop = fmod(hop, 1.0) if moving or joy > 1.0 else 0.0
	var y := sin(hop * PI) * (0.13 if moving else 0.06)
	var press := 1.0 - 0.10 * exp(-pow((hop if hop < 0.5 else 1.0 - hop) / 0.12, 2.0)) if hop > 0.0 else 1.0 + 0.015 * sin(t * 2.6)
	body.scale = Vector3(2.0 - press, press, 2.0 - press)
	var j := clampf(joy * 2.0, 0.0, 1.0)
	head.rotation = Vector3(0.05 * sin(t * 1.7) - 0.10 * j, 0.0, 0.05 * sin(t * 1.1) + 0.22 * j * sin(t * 6.0))
	for s in ears:
		var m := 1.0 if s == "l" else -1.0
		ears[s].rotation = Vector3(0.10 * sin(t * 2.3 + m) + 0.25 * y / 0.13, 0.0, m * 0.06 * sin(t * 1.9) + j * 0.32 * sin(t * 22.0 + m))
	arms["l"].rotation = Vector3(0.0, 0.0, -0.10 * sin(t * 2.6) - 0.9 * j)
	arms["r"].rotation = Vector3(0.0, 0.0, 0.10 * sin(t * 2.6) + 0.9 * j)
	if wave > 0.0: arms["r"].rotation = Vector3(0.0, 0.0, (2.2 + 0.45 * sin(t * 14.0)) * clampf(wave * 3.0, 0.0, 1.0))
	_blink -= dt
	if _blink < -0.18: _blink = _rng.randf_range(1.6, 4.5)
	lids.set_blend_shape_value(lids.find_blend_shape_by_name("blink"), maxf(j, clampf(1.0 - absf(_blink + 0.09) / 0.09, 0.0, 1.0)))
	transform = Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(lean)) * Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3.ONE * size), Vector3(at.x, y, at.y))


func top() -> Vector3:
	return to_global(Vector3(0, 0.74, 0))
