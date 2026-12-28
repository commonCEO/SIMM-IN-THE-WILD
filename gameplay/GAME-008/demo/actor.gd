extends Node3D
# One person in the clearing: the untouched model with its own actions, leaned back as the painting draws people,
# with a turn towards what matters, eyes that blink, a head that lifts while the person speaks, things in the hands and, for Simm,
# a swing of the arm.
# Nothing in the model, its rig or its actions is changed: turns are added after the action, every frame.

const BEAT := 0.4                        # seconds from one step of the walk action to the next
const HOP := 0.045                       # metres; see step()
const LIFT := {"bronkings": 7.0, "leina": 5.0, "simm": 6.0}      # degrees; the camera looks down on everybody, so a speaker lifts the head

const LOWER := {"leina": ["forearm_r", 0.5]}      # share of the painted stance that this arm gives up in a talk, or the flowers hide the smile

signal landed                            # a foot meets the ground

var model: Node3D
var player: AnimationPlayer
var rig: Rig
var lids: Array = []                     # [mesh, blend shape index]
var size := 1.0
var lean := 19.0
var yaw := 0.0                           # where the person looks now, radians, 0 is towards the player
var want := 0.0                          # where the person turns to
var rest := 0.0                          # the direction of the layout: where the person looks when nobody is near
var act := ""
var speed := 1.0
var shut := 0.0                          # 0 open, 1 closed; the blink adds to it
var hop := 0.0
var fright := 0.0                        # a jump because something touched Simm: 1 down to 0
var speaks := false                      # this person takes part in the talk that is on the screen
var lift := 0.0                          # 0..1, how far the head is lifted
var shade: MeshInstance3D                # the soft dark spot on the ground below the feet
var _beat := 0
var _blink := 2.0
var _rng := RandomNumberGenerator.new()


class Rig extends SkeletonModifier3D:
	var turns := []                      # [bone, turn in the person's own space], the painted stance
	var stance := 1.0
	var low := {}                        # bone -> share of its painted turn that is taken back
	var bend := []                       # [bone, turn]: the swing or the reach of this moment
	var gait := []                       # [bone, turn]: the knees while walking
	var nod := []                        # [bone, turn]: the lifted head
	var holds := []                      # {bone, node, rest, local, free}: free things hang straight, others follow the hand

	func _process_modification() -> void:
		var sk := get_skeleton()
		for t in turns: _turn(sk, t[0], Quaternion.IDENTITY.slerp(t[1], stance * (1.0 - low.get(t[0], 0.0))))
		for t in gait: _turn(sk, t[0], t[1])
		for t in bend: _turn(sk, t[0], t[1])
		for t in nod: _turn(sk, t[0], t[1])
		for h in holds:
			var g: Transform3D = sk.get_bone_global_pose(h.bone) * h.rest.affine_inverse()
			h.node.transform = Transform3D(h.local.basis, g * h.local.origin) if h.free else g * h.local

	func _turn(sk: Skeleton3D, bone: int, q: Quaternion) -> void:
		var g := sk.get_bone_global_pose(bone)
		var p := sk.get_bone_parent(bone)
		var up := sk.get_bone_global_pose(p) if p >= 0 else Transform3D()
		sk.set_bone_pose_rotation(bone, (up.affine_inverse() * Transform3D(Basis(q) * g.basis, g.origin)).basis.get_rotation_quaternion())


func setup(it: Dictionary, seed_: int) -> void:
	# it: the person's entry in layout.json
	_rng.seed = seed_
	size = it.scale
	lean = it.get("lean", 0.0)
	yaw = deg_to_rad(it.yaw)
	rest = yaw
	want = yaw
	position = Vector3(it.pos[0], it.pos[1], it.pos[2])
	model = (load("res://assets/%s.glb" % it.asset) as PackedScene).instantiate()
	add_child(model)
	Look.people(model)
	for m in model.find_children("*", "MeshInstance3D", true, false):
		var b: int = m.find_blend_shape_by_name("blink")
		if b >= 0: lids.append([m, b])
	player = model.find_child("AnimationPlayer", true, false)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.playback_default_blend_time = 0.15
	for a in player.get_animation_list(): player.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	var sk := model.find_child("Skeleton3D", true, false) as Skeleton3D
	rig = Rig.new()
	sk.add_child(rig)
	for t in it.get("turn", []):
		var q := Quaternion(t[1], t[2], t[3], t[4]) if t.size() > 4 else Basis.from_euler(Vector3(deg_to_rad(t[1]), deg_to_rad(t[2]), deg_to_rad(t[3]))).get_rotation_quaternion()
		if sk.find_bone(t[0]) >= 0: rig.turns.append([sk.find_bone(t[0]), q])
	for h in it.get("hold", []):
		var o: Node3D = (load("res://assets/%s.glb" % h[1]) as PackedScene).instantiate()
		var rest := sk.get_bone_global_rest(sk.find_bone(h[0]))
		var b := Basis.from_euler(Vector3(deg_to_rad(h[3][0]), deg_to_rad(h[3][1]), deg_to_rad(h[3][2]))).scaled(Vector3.ONE * float(h[4]))
		hold(h[0], o, Transform3D(b, rest.origin + Vector3(h[2][0], h[2][1], h[2][2])), true)
	play("idle")
	step(0.0)


func hold(bone: String, node: Node3D, local: Transform3D, hangs := false) -> void:
	# local: where the thing is in the person's own space while the person stands in the rest pose
	var sk := rig.get_skeleton()
	Look.people(node)
	sk.add_child(node)
	rig.holds.append({"bone": sk.find_bone(bone), "node": node, "rest": sk.get_bone_global_rest(sk.find_bone(bone)), "local": local, "free": hangs})


func drop(node: Node3D) -> void:
	rig.holds = rig.holds.filter(func(h): return h.node != node)
	node.queue_free()


func play(name_: String, speed_ := 1.0) -> void:
	speed = speed_
	if act == name_ or not player.has_animation(name_): return
	act = name_
	player.play(name_)


func face(way: Vector2) -> void:
	if way.length() > 0.01: want = atan2(way.x, way.y)


func ahead() -> Vector2:
	return Vector2(sin(yaw), cos(yaw))


func bone(name_: String) -> int:
	return rig.get_skeleton().find_bone(name_)


func step(dt: float) -> void:
	yaw = lerp_angle(yaw, want, 1.0 - exp(-14.0 * dt))
	player.advance(dt * speed)
	# In the walk action the foot that comes forward drags 9 to 18 mm inside the ground until it passes the other one. It is played as a light run:
	# the knee of the leg that comes forward bends, and the body leaves the ground a little while the legs are apart.
	var up := 0.0
	rig.gait = []
	if act == "walk":
		var p := player.current_animation_position / BEAT
		var much := minf(1.0, speed)
		up = pow(sin(PI * p), 2.0) * HOP * much
		for side in [["r", cos(PI * p)], ["l", -cos(PI * p)]]:
			var k: float = maxf(0.0, side[1]) * much
			rig.gait.append([bone("thigh_" + side[0]), Quaternion(Vector3.RIGHT, deg_to_rad(-20.0 * k))])
			rig.gait.append([bone("shin_" + side[0]), Quaternion(Vector3.RIGHT, deg_to_rad(62.0 * k))])
		if int(p) != _beat:
			_beat = int(p)
			landed.emit()
	lift = lerpf(lift, 1.0 if speaks else 0.0, 1.0 - exp(-6.0 * dt))
	rig.nod = [[bone("head"), Quaternion(Vector3.RIGHT, deg_to_rad(-LIFT.get(str(name), 0.0) * lift))]] if lift > 0.001 else []
	if LOWER.has(str(name)): rig.low = {bone(LOWER[str(name)][0]): LOWER[str(name)][1] * lift}
	hop = lerpf(hop, up, 1.0 - exp(-40.0 * dt))
	fright = maxf(0.0, fright - dt / 0.45)
	model.position.y = hop + 0.17 * sin(fright * PI)
	_blink -= dt
	if _blink < -0.18: _blink = _rng.randf_range(1.8, 5.0)
	var b := maxf(shut, clampf(1.0 - absf(_blink + 0.09) / 0.09, 0.0, 1.0))
	for l in lids: l[0].set_blend_shape_value(l[1], b)
	transform = Transform3D(Basis(Vector3.RIGHT, -deg_to_rad(lean)) * Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3.ONE * size), position)
	if shade and shade.is_inside_tree(): shade.global_transform = Transform3D(Basis(Vector3.UP, yaw), Vector3(position.x + 0.02, 0.010, position.z + 0.01))


func head() -> Vector3:
	# a point above the head, for signs and speech
	return to_global(Vector3(0, {"simm": 1.46, "leina": 1.58, "bronkings": 1.82}.get(str(name), 1.6), 0))
