extends Node3D
## The figure of a boss. Reads the state of boss_rules.gd and shows it: clip, face, glow. Decides nothing.
## Every model has the clips sleep, wake, idle, walk, tired, cool, sit, give, hurt and for each attack <name>_warn and <name>_hit, and the same face parts.

const STRIKE_EARLY := 0.12      # the blades meet the floor this long after the start of a *_hit clip: it starts that much before the strike
const FACES := {                # eyes, brows, mouth
	"sleep": ["closed", "soft", "round"], "wake": ["open", "soft", "round"], "awake": ["open", "soft", "jagged"], "effort": ["open", "soft", "round"],
	"tired": ["open", "soft", "round"], "ouch": ["closed", "soft", "round"], "yawn": ["closed", "soft", "round"], "friend": ["open", "soft", "smile"]}

var model: Node3D
var player: AnimationPlayer
var skin: ShaderMaterial
var parts := {}
var clip := ""
var mode := ""
var cool := 0.0
var _hitting := 0.0             # rest of a *_hit clip that may play on into the pause
var _ouch := 0.0
var _touched := 0.0
var _heat := 0.6
var _was := Vector2.ZERO
var _moves := 0.0
var _struck := false
var _giving := 0.0
var _blink := 3.0
var _t := 0.0
var _bones: Skeleton3D
var _head := 0
var _blossoms: Node3D             # something that only the friend wears
var look := {}
var all_round := false              # the attack that runs has no direction


func setup(look_: Dictionary) -> void:
	look = look_
	name = look.model
	model = (load("res://assets/%s.glb" % look.model) as PackedScene).instantiate()
	add_child(model)
	skin = ShaderMaterial.new()
	skin.shader = load("res://figure.gdshader")
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		m.layers = 3
		var b := m.mesh.surface_get_material(0) as BaseMaterial3D
		if skin.get_shader_parameter("hot") == null: skin.set_shader_parameter("hot", b.albedo_texture)
		m.material_override = skin
		for kind in ["eyes", "brows", "mouth"]:
			if str(m.name).begins_with(kind + "_"):
				if not parts.has(kind): parts[kind] = {}
				parts[kind][str(m.name).trim_prefix(kind + "_")] = m
	skin.set_shader_parameter("cold", load("res://assets/%s_cool.png" % look.model))
	skin.set_shader_parameter("glow", load("res://assets/%s_glow.png" % look.model))
	skin.set_shader_parameter("tall", float(look.tall))
	skin.set_shader_parameter("crust", float(look.get("crust", 1.0)))
	_bones = model.find_child("Skeleton3D", true, false)
	_head = _bones.find_bone("head")
	player = model.find_child("AnimationPlayer", true, false)
	player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	player.playback_default_blend_time = 0.18
	_blossoms = model.find_child("blossoms", true, false)
	for a in ["sleep", "idle", "walk", "tired", "sit"]:
		player.get_animation(a).loop_mode = Animation.LOOP_LINEAR


func _play(id: String, speed := 1.0, blend := -1.0) -> void:
	if not player.has_animation(id): id = "idle"            # a new attack in the data has no clip yet
	clip = id
	player.play(id, blend, speed)
	if player.get_animation(id).loop_mode == Animation.LOOP_NONE: player.seek(0.0)


func _length(id: String) -> float:
	return player.get_animation(id if player.has_animation(id) else "idle").length


func _face(id: String) -> void:
	var f: Array = FACES[id]
	var want := {"eyes": f[0], "brows": f[1], "mouth": f[2]}
	if _blink < 0.0 and want.eyes == "open": want.eyes = "closed"
	for kind in parts:
		for v in parts[kind]: parts[kind][v].visible = v == want[kind]


func knocked() -> void:
	_ouch = 0.28
	_touched = 1.0


func gives() -> void:
	_giving = _length("give")
	_play("give")


## Every frame. `f` is the fight of boss_rules.gd.
func show_state(f: Dictionary, dt: float) -> void:
	_t += dt
	_ouch -= dt
	_hitting -= dt
	_giving -= dt
	_touched = move_toward(_touched, 0.0, dt * 5.0)
	_blink -= dt
	if _blink < -0.14: _blink = 2.0 + fmod(_t * 1.7, 2.5)
	var at := Vector2(f.x, f.y)
	_moves = lerpf(_moves, 1.0 if at.distance_to(_was) > 4.0 * dt else 0.0, 1.0 - exp(-10.0 * dt))
	_was = at
	position = Vector3(f.x * 0.025, 0, f.y * 0.025)
	var way := Vector2.from_angle(f.face)
	if f.mode in ["sleep", "tired", "cool", "won"]: way = Vector2(way.x * 0.35, 1.0)      # resting, it shows its face to the player
	elif f.mode in ["warn", "strike"] and all_round: way = Vector2(way.x * 0.55, maxf(0.6, way.y))      # and so it does when the attack has no direction: the warning is clearest from the front
	rotation.y = lerp_angle(rotation.y, atan2(way.x, way.y), 1.0 - exp(-7.0 * dt))
	var fresh: bool = f.mode != mode
	mode = f.mode
	if fresh: _struck = false
	var face := "awake"
	var heat := 0.7
	match mode:
		"sleep":
			if clip != "sleep": _play("sleep", 1.0, 0.5)
			face = "sleep"
			heat = 0.35 + 0.12 * sin(_t * TAU / 3.0)
		"wake":
			if fresh: _play("wake", _length("wake") / f.d, 0.3)
			face = "sleep" if f.t < 0.5 else "wake"
		"turn":
			if fresh: _play("idle", 1.0, 0.2)
			face = "wake"
			heat = 1.4
		"pause":
			if _hitting <= 0.0:
				var want := "walk" if _moves > 0.5 else "idle"
				if clip != want: _play(want, 0.75 if want == "walk" else 1.0, 0.2)
		"warn":
			if fresh: _play(f.attack + "_warn", _length(f.attack + "_warn") / maxf(0.1, f.d - STRIKE_EARLY), 0.12)
			if not _struck and f.t >= f.d - STRIKE_EARLY: _hit(f.attack)
			heat = 0.8 + 1.1 * clampf(f.t / f.d, 0.0, 1.0)
			face = "effort"                                 # it takes a deep breath: something is coming, and nothing in the face threatens
		"strike":
			if not _struck: _hit(f.attack)
			heat = 1.9
		"tired":
			if clip != "tired" and _hitting <= 0.0: _play("tired", 1.0, 0.3)
			face = "tired"
			heat = 0.3
		"cool":
			if fresh: _play("cool", _length("cool") / f.d, 0.25)
			face = "tired" if f.t < 0.5 else "yawn" if f.t < f.d * 0.72 else "friend"
			heat = 0.3
			cool = maxf(cool, smoothstep(0.1, 0.7, f.t / f.d))
		"won":
			cool = move_toward(cool, 1.0, dt * 2.0) if not fresh or clip == "cool" else 1.0
			if _giving <= 0.0 and clip != "sit": _play("sit", 1.0, 0.3)
			face = "friend"
			heat = 0.0
	if mode != "won" and mode != "cool": cool = 0.0
	if _ouch > 0.0 and not mode in ["cool", "won"]: face = "ouch"
	_face(face)
	_heat = lerpf(_heat, heat, 1.0 - exp(-6.0 * dt))
	skin.set_shader_parameter("heat", _heat)
	skin.set_shader_parameter("cool", cool)
	if _blossoms:
		_blossoms.visible = cool > 0.3
	skin.set_shader_parameter("touched", _touched)
	var s := 1.0 + 0.05 * _touched * sin(_touched * PI)
	model.scale = Vector3(s, 2.0 - s, s)
	player.advance(dt)


func _hit(attack: String) -> void:
	_struck = true
	_play(attack + "_hit", 1.0, 0.05)
	_hitting = _length(attack + "_hit") - 0.05


## The middle of the head as the clip has it now.
func head() -> Vector3:
	var sk: Skeleton3D = _bones
	return sk.global_transform * (sk.get_bone_global_pose(_head) * Vector3(0, 0.28, 0))


## Where the bar hangs.
func top() -> Vector3:
	return global_position + Vector3(0, look.top_asleep if mode == "sleep" else look.top, 0)
